import httpx
import time
from token_source import load_tokens, save_tokens

WHOOP_API = "https://api.prod.whoop.com/developer/v2"
TOKEN_URL = "https://api.prod.whoop.com/oauth/oauth2/token"

class WhoopClient:
    def __init__(self, client_id, client_secret):
        self.client_id = client_id
        self.client_secret = client_secret
        tokens = load_tokens()
        if not tokens:
            raise RuntimeError("No tokens — run bootstrap_oauth.py first")
        self.access_token = tokens["access_token"]
        self.refresh_token = tokens["refresh_token"]
        self.expires_at = tokens["expires_at"]

    async def _ensure_fresh(self):
        if time.time() < self.expires_at - 60:
            return
        async with httpx.AsyncClient() as c:
            r = await c.post(TOKEN_URL, data={
                "grant_type": "refresh_token",
                "refresh_token": self.refresh_token,
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "scope": "offline",
            })
            r.raise_for_status()
            data = r.json()
        self.access_token = data["access_token"]
        self.refresh_token = data.get("refresh_token", self.refresh_token)
        self.expires_at = time.time() + data["expires_in"]
        save_tokens({
            "access_token": self.access_token,
            "refresh_token": self.refresh_token,
            "expires_at": self.expires_at,
        })

    async def _get(self, path, params=None):
        await self._ensure_fresh()
        async with httpx.AsyncClient() as c:
            r = await c.get(
                f"{WHOOP_API}{path}",
                headers={"Authorization": f"Bearer {self.access_token}"},
                params=params,
            )
            r.raise_for_status()
            return r.json()

    async def get_recovery(self, limit=7, start=None, end=None):
        params = {"limit": limit}
        if start: params["start"] = start
        if end: params["end"] = end
        return await self._get("/recovery", params)

    async def get_cycles(self, limit=7, start=None, end=None):
        params = {"limit": limit}
        if start: params["start"] = start
        if end: params["end"] = end
        return await self._get("/cycle", params)

    async def get_sleep(self, limit=7, start=None, end=None):
        params = {"limit": limit}
        if start: params["start"] = start
        if end: params["end"] = end
        return await self._get("/activity/sleep", params)

    async def get_workouts(self, limit=10, start=None, end=None):
        params = {"limit": limit}
        if start: params["start"] = start
        if end: params["end"] = end
        return await self._get("/activity/workout", params)

    async def get_profile(self):
        return await self._get("/user/profile/basic")
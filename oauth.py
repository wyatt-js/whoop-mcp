import os, secrets, webbrowser, time, httpx
from urllib.parse import urlencode
from fastapi import FastAPI, Request
from dotenv import load_dotenv
import uvicorn
from token_source import save_tokens

load_dotenv()
CLIENT_ID = os.environ["WHOOP_CLIENT_ID"]
CLIENT_SECRET = os.environ["WHOOP_CLIENT_SECRET"]
REDIRECT_URI = "http://localhost:8000/callback"
SCOPES = "read:recovery read:cycles read:sleep read:workout read:profile read:body_measurement offline"

state = secrets.token_urlsafe(16)
auth_url = "https://api.prod.whoop.com/oauth/oauth2/auth?" + urlencode({
    "client_id": CLIENT_ID,
    "redirect_uri": REDIRECT_URI,
    "response_type": "code",
    "scope": SCOPES,
    "state": state,
})

app = FastAPI()

@app.get("/callback")
async def callback(request: Request):
    if request.query_params.get("state") != state:
        return "State mismatch — abort"
    code = request.query_params["code"]
    async with httpx.AsyncClient() as c:
        r = await c.post(
            "https://api.prod.whoop.com/oauth/oauth2/token",
            data={
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": REDIRECT_URI,
                "client_id": CLIENT_ID,
                "client_secret": CLIENT_SECRET,
            },
        )
        r.raise_for_status()
        data = r.json()
    save_tokens({
        "access_token": data["access_token"],
        "refresh_token": data["refresh_token"],
        "expires_at": time.time() + data["expires_in"],
    })
    return "Success — tokens saved. You can close this tab and kill the server."

print("Open this if your browser didn't:", auth_url)
webbrowser.open(auth_url)
uvicorn.run(app, port=8000)
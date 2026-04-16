import os, json, asyncio
from dotenv import load_dotenv
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
from whoop import WhoopClient

load_dotenv()

client = WhoopClient(
    client_id=os.environ["WHOOP_CLIENT_ID"],
    client_secret=os.environ["WHOOP_CLIENT_SECRET"],
)

app = Server("whoop")

@app.list_tools()
async def list_tools():
    return [
        Tool(
            name="get_recovery",
            description="Get WHOOP recovery scores (HRV, RHR, recovery %).",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "default": 7},
                    "start": {"type": "string", "description": "ISO 8601 datetime"},
                    "end": {"type": "string", "description": "ISO 8601 datetime"},
                },
            },
        ),
        Tool(
            name="get_sleep",
            description="Get WHOOP sleep data (stages, efficiency, disturbances).",
            inputSchema={"type": "object", "properties": {
                "limit": {"type": "integer", "default": 7},
                "start": {"type": "string", "description": "ISO 8601 datetime"},
                "end": {"type": "string", "description": "ISO 8601 datetime"},
            }},
        ),
        Tool(
            name="get_cycles",
            description="Get WHOOP physiological cycles (day strain, avg HR, kJ).",
            inputSchema={"type": "object", "properties": {
                "limit": {"type": "integer", "default": 7},
                "start": {"type": "string", "description": "ISO 8601 datetime"},
                "end": {"type": "string", "description": "ISO 8601 datetime"},
            }},
        ),
        Tool(
            name="get_workouts",
            description="Get recent WHOOP workouts (strain, HR zones, sport).",
            inputSchema={"type": "object", "properties": {
                "limit": {"type": "integer", "default": 10},
                "start": {"type": "string", "description": "ISO 8601 datetime"},
                "end": {"type": "string", "description": "ISO 8601 datetime"},
            }},
        ),
        Tool(
            name="get_profile",
            description="Get WHOOP user profile.",
            inputSchema={"type": "object", "properties": {}},
        ),
    ]

@app.call_tool()
async def call_tool(name, arguments):
    handlers = {
        "get_recovery": client.get_recovery,
        "get_sleep": client.get_sleep,
        "get_cycles": client.get_cycles,
        "get_workouts": client.get_workouts,
        "get_profile": client.get_profile,
    }
    result = await handlers[name](**arguments)
    return [TextContent(type="text", text=json.dumps(result, indent=2))]

async def main():
    async with stdio_server() as (read, write):
        await app.run(read, write, app.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
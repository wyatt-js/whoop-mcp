# WHOOP Claude MCP

1. Setup Env (Create App in WHOOP dev portal)
```
WHOOP_CLIENT_ID=
WHOOP_CLIENT_SECRET=
```

2. Install dependencies
```
pip install -r requirements.txt
```

2. Write tokens with OAuth

```
python oauth.py
```

3. Edit claude config

```
{
  "mcpServers": {
    "whoop": {
      "command": "python3",
      "args": ["[PATH_TO_server.py]"]
    }
  }
}
```
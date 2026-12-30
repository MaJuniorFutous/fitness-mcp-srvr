import json
from urllib.request import Request, urlopen

URL = "http://127.0.0.1:8000/mcp"


def test_mcp_srvr(method, params=None, request_id=None):
    payload = {
        "jsonrpc": "2.0",
        "method": method,
        "params": params or {}
    }

    if request_id is not None:
        payload["id"] = request_id

    request = Request(
        URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "MCP-Protocol-Version": "2026-07-28"
        },
        method="POST"
    )

    with urlopen(request) as response:
        body = response.read()

        if body: return json.loads(body)


# 1. Initialize
print(test_mcp_srvr(
    "initialize",
    {
        "protocolVersion": "2026-07-28",
        "capabilities": {},
        "clientInfo": {
            "name": "test-client",
            "version": "1.0.0"
        }
    },
    request_id=1
))

# 2. Complete initialization
test_mcp_srvr("notifications/initialized")

# 3. Discover tools
print(test_mcp_srvr("tools/list", request_id=2))

# 4. Execute a tool
print(test_mcp_srvr(
    "tools/call",
    {
        "name": "add",
        "arguments": {
            "a": 10,
            "b": 19
        }
    },
    request_id=3
))
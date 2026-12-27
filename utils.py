import json
from urllib.request import Request, urlopen

def send(method, params=None, request_id=None):
    payload = {
        "jsonrpc": "2.0",
        "method": method,
        "params": params or {}
    }

    if request_id is not None:
        payload["id"] = request_id

    request = Request(
        'http://192.168.1.12:5000/api/body_weight',
        data=json.dumps(payload).encode("utf-8"),
        # headers={
        #     "Content-Type": "application/json",
        #     "Accept": "application/json",
        # },
        method="POST"
    )

    with urlopen(request) as response:
        body = response.read()

        if body: return json.loads(body)
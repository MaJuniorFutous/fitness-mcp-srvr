import json
from urllib.request import Request, urlopen
from urllib.parse import urlencode

def send(endpoint: str, data: dict):
    request = Request(
        endpoint,
        data=urlencode(data).encode("utf-8"),
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json"
        },
        method="POST"
    )

    with urlopen(request) as response:
        body = response.read()
        if body:
            return json.loads(body)
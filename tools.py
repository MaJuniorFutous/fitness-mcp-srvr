from utils import send

def add_numbers(a: int | float, b: int | float) -> float | int:
    if (
        isinstance(a, bool) or
        isinstance(b, bool) or
        not isinstance(a, (int, float)) or
        not isinstance(b, (int, float))
    ): raise TypeError("Arguments must be integers or floats")
    return a + b

def get_system_name():
    import platform
    return platform.node()

def post_bodyweight(bodyweight: float | int):
    return send(
        "http://172.17.0.2:5000/api/body_weight",
        {"body_weight": bodyweight}
    )


TOOLS = [
    {
        "name": "add_numbers",
        "description": "Adds two numbers together.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "a": {
                    "type": "number",
                    "description": "First number."
                },
                "b": {
                    "type": "number",
                    "description": "Second number."
                }
            },
            "required": ["a", "b"],
            "additionalProperties": False
        },
        "handler": add_numbers
    },
    {
        "name": "get_system_name",
        "description": "Return the server hostname.",
        "inputSchema": {
            "type": "object",
            "properties": {},
            "additionalProperties": False
        },
        "handler": get_system_name
    },
    {
        "name": "post_bodyweight",
        "description": "Post a bodyweight to our fitness Flask API.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "bodyweight": {
                    "type": "number",
                    "description": "A number, int or float, representing a bodyweight."
                },
            },
            "additionalProperties": False
        },
        "handler": post_bodyweight
    }
]
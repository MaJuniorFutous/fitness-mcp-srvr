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
    }
]
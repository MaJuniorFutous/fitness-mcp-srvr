def add_numbers(a: float, b: float) -> float:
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
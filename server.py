
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

from tools import TOOLS, get_system_name, add_numbers


# --------------------------------------------------
# Configuration
# --------------------------------------------------

with open("config.json", "r") as f:
    CONFIG = json.load(f)["server"]

HOST = CONFIG["host"]
PORT = CONFIG["port"]
ENDPOINT = CONFIG["endpoint"]


# --------------------------------------------------
# MCP tool implementation
# --------------------------------------------------

# def add_numbers(a: int | float, b: int | float) -> int | float: 
#     return a + b

# --------------------------------------------------
# JSON-RPC response helpers
# --------------------------------------------------

def jsonrpc_result(request_id: int, result: dict):
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "result": result
    }

def jsonrpc_error(request_id: int, code, message: str):
    # https://modelcontextprotocol.io/specification/2026-07-28/server/tools?trk=public_post_comment-text&utm_source=chatgpt.com#error-handling
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "error": {
            "code": code,
            "message": message
        }
    }

def get_tool_obj(params):
    tool_name = params.get("name")
    arguments = params.get("arguments", {})

    # Find the requested tool
    tool = next(
        (t for t in TOOLS if t["name"] == tool_name),
        None
    )

    if tool is None:
        raise ValueError(f"Unknown tool: {tool_name}")

    return tool

# --------------------------------------------------
# MCP request handler
# --------------------------------------------------

def handle_request(request):
    '''
    eg structure: 
    {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {
            "name": "get_weather",
            "arguments": {
            "location": "New York"
            }
        }
    }
    '''
    # Validate JSON-RPC envelope
    if request.get("jsonrpc") != "2.0":
        #? JSON RPC error so use jsonrpc_result
        return jsonrpc_error(
            request.get("id"),
            -32600,
            "Invalid JSON-RPC version"
        )

    method = request.get("method")
    params = request.get("params", {})
    request_id = request.get("id")

    # ----------------------------------------------
    # Initialization
    # ----------------------------------------------

    if method == "initialize":
        '''
            {
                _meta?: { [key: string]: unknown };
                protocolVersion: string;
                capabilities: ServerCapabilities;
                serverInfo: Implementation;
                instructions?: string;
                [key: string]: unknown;
            }
        '''
        return jsonrpc_result(request_id, {
            "protocolVersion": "2026-07-28",
            "capabilities": {
                "experimental": {"my-feature": {}},
                # "logging": {},
                # "completions": {},
                # "prompts": {"listChanged": False}, #TODO: Need to impliment sending notofication to clients
                # "resources": {"subscribe": False, "listChanged": False},
                "tools": {"listChanged": False}, #TODO: Need to impliment sending notofication to clients
                # "tasks": {
                #     "list": {},
                #     "cancel": {},
                #     "requests": {"tools": {"call": {}}},
                # },
            },
            "serverInfo": {
                "name": CONFIG["name"],
                "title": "Fitness MCP server.",
                "version": CONFIG["version"],
                "description": "An MCP server exposing tools related to diet and training.",
                # "icons": [
                #     {
                #         "src": "https://example.com/server-icon.svg",
                #         "mimeType": "image/svg+xml",
                #         "sizes": ["any"]
                #     }
                # ],
                # "websiteUrl": "https://example.com/server"
            },
            "instructions": """
                This MCP server provides access to the user's personal health, fitness, and nutrition data.

                It serves as the central interface for managing and retrieving information related to:
                - Body weight and weight trends
                - Workout routines, exercises, and strength training progress
                - Dietary intake, nutrition, and macronutrients
                - Fitness goals and historical measurements

                When interacting with the server:
                - Use the appropriate tools to record or retrieve information.
                - Preserve historical records rather than overwriting existing measurements.
                - Interpret dates and measurements accurately.
                - Do not assume missing information or fabricate data.
                - Confirm ambiguous inputs before recording them.

                The server is designed to support a personal fitness application and
                provide structured access to the user's fitness history.
            """
        })

    # ----------------------------------------------
    # Client initialization notification
    # ----------------------------------------------

    if method == "notifications/initialized":
        return None

    # ----------------------------------------------
    # Tool discovery
    # ----------------------------------------------

    if method == "tools/list":
        return jsonrpc_result(
            request_id,
            {'tools': [{k: (v.__name__ if k == "handler" else v) for k, v in tool.items()}
            for tool in TOOLS]}
        )

    # ----------------------------------------------
    # Tool execution
    # ----------------------------------------------

    if method == "tools/call":
        requested_tool_name = params.get("name")
        arguments = params.get("arguments", {})

        tool_obj = get_tool_obj(params=params)
        '''
            eg structure: 
            [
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
                }
            ]
        '''

        if requested_tool_name == "add_numbers":
            try:
                a = arguments["a"]
                b = arguments["b"]

                result = tool_obj["handler"](**arguments)
            except KeyError as e:
                return jsonrpc_result(request_id, {
                    "content": [{"type": "text", "text": str(e)}],
                    "isError": True
                })
            except TypeError as e:
                return jsonrpc_result(request_id, {
                    "content": [{"type": "text", "text": str(e)}],
                    "isError": True
                })
            else:
                return jsonrpc_result(request_id, {
                    "content": [{"type": "text", "text": str(result)}],
                    "isError": False
                })
        elif requested_tool_name == 'post_bodyweight':
            ...
            
        #TODO: Add more tools, if no tool IDd, return unknown requested tool
        else:
            #? Tool error so use jsonrpc_result
            return jsonrpc_error(
                request_id,
                -32602,
                "Unknown tool"
            )

    if method == "ping":
        return jsonrpc_result(request_id, {})
    
    # ----------------------------------------------
    # Unknown method
    # ----------------------------------------------

    return jsonrpc_error(
        request_id,
        -32601,
        "Method not found"
    )


# --------------------------------------------------
# HTTP transport
# --------------------------------------------------

class MCPRequestHandler(BaseHTTPRequestHandler):

    def do_POST(self):
        if urlparse(self.path).path != ENDPOINT:
            self.send_error(404)
            return

        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)
        self.log_message(f"body: {body}")

        try:
            request = json.loads(body)
        except json.JSONDecodeError:
            self.send_error(400, "Invalid JSON")
            return
        else: self.log_message(f"request: {request}")

        response = handle_request(request)
        self.log_message(f"Response: {response}")

        # Notifications do not receive JSON-RPC responses
        if response is None:
            self.send_response(202)  # (Accepted)
            self.end_headers()
            return

        response_body = json.dumps(response).encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response_body)))
        self.end_headers()

        self.wfile.write(response_body)

    def log_message(self, format, *args):
        print(format % args)


# --------------------------------------------------
# Start server
# --------------------------------------------------

if __name__ == "__main__":
    # local tester
    # print(handle_request(
    #     {
    #         "jsonrpc": "2.0",
    #         "id": 1,
    #         "method": "initialize",
    #         "params": {
    #             "protocolVersion": "2026-07-28",
    #             "capabilities": {},
    #             "clientInfo": {
    #                 "name": "testing-mcp-client",
    #                 "version": "1.0.0"
    #             }
    #         }
    #     }
    # ))
    # print(handle_request(
    #     {
    #         "jsonrpc": "2.0",
    #         "method": "notifications/initialized"
    #     }
    # ))
    # print(handle_request(
    #     {
    #         "jsonrpc": "2.0",
    #         "id": 2,
    #         "method": "tools/list"
    #     }
    # ))
    # print(handle_request(
    #     {
    #         "jsonrpc": "2.0",
    #         "id": 3,
    #         "method": "tools/call",
    #         "params": {
    #             "name": "add_numbers",
    #             "arguments": {
    #                 "a": 10,
    #                 "b": 20
    #             }
    #         }
    #     }
    # ))



    server = HTTPServer(
        (HOST, PORT),
        MCPRequestHandler
    )

    print(f"MCP server listening on http://{HOST}:{PORT}{ENDPOINT}")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Shutting down server")
        server.server_close()
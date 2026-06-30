import os
import asyncio
from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp.client.session import ClientSession

# Path to the mcp-server-gmail entrypoint
MCP_SERVER_SCRIPT = os.path.abspath(os.path.join(
    os.path.dirname(__file__), "../../../mcp-server-gmail/mcp_server_gmail/server.py"
))

MCP_PYTHON_EXE = os.path.abspath(os.path.join(
    os.path.dirname(__file__), "../../../mcp-server-gmail/venv/Scripts/python.exe"
))

class GmailMCPClient:
    def __init__(self):
        self.server_params = StdioServerParameters(
            command=MCP_PYTHON_EXE,
            args=[MCP_SERVER_SCRIPT]
        )
    async def call_tool(self, tool_name: str, arguments: dict) -> list:
        async with stdio_client(self.server_params) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                result = await session.call_tool(tool_name, arguments)
                return result.content

mcp_client = GmailMCPClient()

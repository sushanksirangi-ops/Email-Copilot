import asyncio
import sys
import os

# Add backend to path so we can import from app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "backend")))

from app.mcp.client import mcp_client

async def test():
    try:
        await mcp_client.connect()
        result = await mcp_client.call_tool("list_emails", {"max_results": 1})
        print("Success:", result[0].text)
    except Exception as e:
        import traceback
        traceback.print_exc()
    finally:
        await mcp_client.close()

if __name__ == "__main__":
    asyncio.run(test())

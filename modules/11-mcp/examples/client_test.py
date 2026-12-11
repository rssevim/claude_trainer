"""Module 11 — A minimal client that tests the MCP server without an LLM.

Starts the server as a subprocess (stdio), lists the tools and calls a few of them.
This is exactly what an MCP host (Claude Code, Claude Desktop...) does behind the scenes.

Run: python modules/11-mcp/examples/client_test.py
"""
import asyncio
import sys
from pathlib import Path

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

SERVER = Path(__file__).with_name("task_server.py")


async def main() -> None:
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("Tools:")
            for t in tools.tools:
                print(f"  - {t.name}: {(t.description or '').splitlines()[0]}")

            for name, args in [("add_task", {"title": "Finish the MCP module", "priority": "high"}),
                               ("search_tasks", {"keyword": ""})]:
                result = await session.call_tool(name, args)
                text = " ".join(getattr(c, "text", "") for c in result.content)
                print(f"\n{name}({args}) →\n{text}")


if __name__ == "__main__":
    asyncio.run(main())

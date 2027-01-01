"""Call an MCP server with no model in between, to tell whether the tool itself is failing.

uv run 01-mcp/try_server.py                                      list and test hello.py
uv run 01-mcp/try_server.py 01-mcp/adrs.py                       list the tools in adrs.py
uv run 01-mcp/try_server.py 01-mcp/adrs.py read_adr '{"number": 19}'
"""

import asyncio
import json
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

HELLO = Path(__file__).with_name("hello.py")


async def main(server: str, tool: str | None, arguments: dict) -> None:
    params = StdioServerParameters(command=sys.executable, args=[server])
    async with Client(params) as client:
        print("Tools:")
        for item in (await client.list_tools()).tools:
            print(f"  {item.name}: {item.description}")

        if tool is None:
            return
        result = await client.call_tool(tool, arguments)
        print(f"\n{tool}({arguments}) -> {'ERROR' if result.is_error else 'ok'}")
        for block in result.content:
            print(getattr(block, "text", block))


if __name__ == "__main__":
    args = sys.argv[1:] or [str(HELLO), "add", '{"a": 2, "b": 3}']
    asyncio.run(main(args[0], args[1] if len(args) > 1 else None, json.loads(args[2]) if len(args) > 2 else {}))

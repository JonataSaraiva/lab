"""Minimal MCP server. Use it as a template for the ADR server."""

import sys

from mcp.server import MCPServer

mcp = MCPServer("hello")


# The model only sees the name, the docstring and the types: they decide whether the tool gets used.
@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two integers."""
    # Over stdio, stdout is the protocol channel. Logs always go to stderr.
    print(f"add({a}, {b})", file=sys.stderr)
    return a + b


@mcp.resource("greeting://{name}")
def greeting(name: str) -> str:
    """Greet a person by name."""
    return f"Hello, {name}!"


if __name__ == "__main__":
    mcp.run()

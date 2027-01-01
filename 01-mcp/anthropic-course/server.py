from datetime import date
from typing import Any

import httpx2  # an HTTP library that comes with the SDK
import logging

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

mcp = MCPServer("rooms")
logger = logging.getLogger(__name__)

# your tools use this connection to call the booking API
api = httpx2.AsyncClient(base_url="https://booking.example.com")

@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
async def find_available_rooms(
    day: date, hour: int, people: int = 1
) -> dict[str, Any]:
    """Find rooms that are available for one hour and seat enough people."""
    result: dict[str, Any] = {}

    # Inside a tool:
    logger.info("Searching rooms")  # goes to standard error right away

    return result


if __name__ == "__main__":
    mcp.run()
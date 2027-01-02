from datetime import date
from pydantic import Field
from typing import Any
from typing import Annotated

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
    day: date, 
    hour: Annotated[int, Field(ge=0, le=23)], 
    people: int = 1
) -> dict[str, Any]:
    """Find rooms that are available for one hour and seat enough people."""
    logger.info("Searching rooms")  # goes to standard error right away
    try:
        response = await api.get("/rooms", params={"day": day.isoformat(), "hour": hour, "people": people})
    except httpx2.RequestError:  # the API didn't reply
        response = None

    if response is None or response.status_code >= 500:
        raise ToolError("The booking API did not answer. Searching changes nothing, so it is safe to try again.")
    if response.is_error:
        raise ToolError(f"The search failed with status {response.status_code}. Check the day, hour and people.")

    rooms = response.json()
    if not rooms:
        return {"rooms": [], "message": f"No rooms for {people} at {hour}:00 on {day}. Try another hour."}
    return {"rooms": rooms}

@mcp.tool(
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=False
    ),
)
async def book_room(
    room_id: int, 
    day: date, 
    hour: Annotated[int, Field(ge=0, le=23)]
) -> dict[str, Any]:
    """Book a room for one hour. Use an id from find_available_rooms."""
    try:
        response = await api.post("/book", json={"room_id": room_id, "day": day.isoformat(), "hour": hour})  # use await api.post() to send the booking
    except httpx2.RequestError:  # the API didn't reply
        response = None

    if response is None or response.status_code >= 500:
        raise ToolError(
            "The booking may or may not have gone through. "
            "Do not retry or book another room. Ask the person to check."
        )
    if response.status_code == 404:
        raise ToolError(
            f"No room has the ID {room_id}. "
            "Call find_available_rooms to look up the room's ID."
        )
    if response.is_error:
        raise ToolError(
            f"The booking failed with status {response.status_code}. The room is not booked.")

    return {"booked": True, "room_id": room_id, "day": day.isoformat(), "hour": hour}


if __name__ == "__main__":
    mcp.run()
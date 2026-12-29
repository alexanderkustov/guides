"""A local read-only MCP service exposing the fictional household catalogue."""
import json
from pathlib import Path
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp=MCPServer("Personal admin records")
PATH=Path(__file__).with_name("records.json")

def records():
    with PATH.open("rb") as f:
        raw=f.read(65_537)
    if len(raw)>65_536:raise ToolError("Catalogue too large")
    return json.loads(raw)

@mcp.tool()
def list_household_notices() -> dict[str, list[dict[str, str | None]]]:
    """Read household-only notices, including completed and later tasks."""
    return {"notices":[n for n in records()["notices"] if n["scope"]=="household"]}

@mcp.tool()
def lookup_receipt(item_id:str) -> dict[str, str]:
    """Read one approved receipt by exact ID, not a file path."""
    data=records()["receipts"]
    if item_id not in data:raise ToolError("Unknown receipt")
    return dict(data[item_id])

if __name__=="__main__":mcp.run(transport="stdio")

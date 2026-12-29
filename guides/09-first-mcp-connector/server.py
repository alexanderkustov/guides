"""A tiny local, read-only MCP server. All entries are fictional."""
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("Household receipts")
RECORDS = {
    "washer": {"item": "Washing machine", "purchase_date": "2026-03-14",
               "recorded_warranty_end": "2028-03-14", "receipt_reference": "RECEIPT-001"},
    "headphones": {"item": "Headphones", "purchase_date": "2026-08-02",
                   "recorded_warranty_end": "2027-08-02", "receipt_reference": "RECEIPT-002"},
}

@mcp.tool()
def list_items() -> dict[str, str]:
    """List approved household item IDs and names."""
    return {key: record["item"] for key, record in RECORDS.items()}

@mcp.tool()
def lookup_receipt(item_id: str) -> dict[str, str]:
    """Retrieve an approved receipt record using its exact item ID."""
    if item_id not in RECORDS:
        raise ToolError("Unknown item ID; use list_items")
    return dict(RECORDS[item_id])

if __name__ == "__main__":
    mcp.run(transport="stdio")

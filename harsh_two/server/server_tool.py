
from __future__ import annotations

from fastmcp import FastMCP

mcp = FastMCP(
    name="harshtest-tools",
    instructions="Demonstrates basic tool registration and discovery",
)


@mcp.tool
async def get_products(query: str) -> list[dict]:
    """Retrieve products from the catalog matching a search query."""
    catalog = [
        {"id": 1, "name": "T-Shirt", "category": "apparel"},
        {"id": 2, "name": "Shoes", "category": "footwear"},
        {"id": 5, "name": "Jeans", "category": "apparel"},
    ]
    if not query.strip():
        return catalog
    q = query.lower()
    return [p for p in catalog if q in p["name"].lower() or q in p["category"]]



@mcp.tool
def product_count() -> int:
    """Return the total number of products in the catalog."""
    return 3


@mcp.tool
def catalog_summary() -> dict:
    """Return a summary of the product catalog."""
    return {
        "total_products": 3,
        "categories": ["apparel", "footwear"],
        "server": mcp.name,
    }
    
    
if __name__ == "__main__":
    mcp.run()    

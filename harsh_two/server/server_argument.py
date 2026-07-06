from __future__ import annotations

from typing import Annotated, Literal

from fastmcp import FastMCP
from pydantic import Field

mcp = FastMCP(name="harshtest-arguments")

@mcp.tool
async def find_products(
    query: Annotated[str, Field(description="Search query for products")] = "",
    limit: Annotated[int, Field(description="Maximum number of products to return")] = 10,
) -> list[dict]:
    """Retrieve products from the catalog matching a search query."""
    catalog = [
        {"id": 1, "name": "T-Shirt", "category": "apparel"},
        {"id": 2, "name": "Shoes", "category": "footwear"},
        {"id": 5, "name": "Jeans", "category": "apparel"},
    ]
    if query.strip():
        q = query.lower()
        catalog = [p for p in catalog if q in p["name"].lower()]
    return catalog[:limit]




@mcp.tool
async def place_order(
    product_id: Annotated[int, "ID of the product to order"],
    amount: Annotated[
        int,
        Field(
            default=5,
            description="Number of items to order",
            ge=3,
            le=10,
        ),
    ] = 5,
) -> str:
    """Place an order for a product."""
    return f"Order {product_id} successfully placed for {amount} items"


@mcp.tool
async def sort_products(
    by: Annotated[Literal["name", "id","price"], "Field to sort by"] = "name",
    descending: Annotated[bool, "Sort in descending order"] = False,
) -> list[dict]:
    """Return products sorted by the chosen field."""
    products = [
        {"id": 5, "name": "Jeans", "price": 49},
        {"id": 2, "name": "Shoes", "price": 89},
    ]
    products.sort(key=lambda p: p[by], reverse=descending)
    return products


if __name__ == "__main__":
    mcp.run()

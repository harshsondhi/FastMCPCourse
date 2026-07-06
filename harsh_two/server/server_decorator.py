
from __future__ import annotations

from fastmcp import FastMCP
from mcp.types import Icon

mcp = FastMCP(name="harshtest-decorator")

_SEARCH_ICON = Icon(
    src="https://upload.wikimedia.org/wikipedia/commons/5/55/Magnifying_glass_icon.svg"
)


@mcp.tool(
    name="find_products",
    description="Search for products in the catalog",
    icons=[_SEARCH_ICON],
    tags=["search", "product"],
    meta={"version": "1.0", "author": "Harsh"},
)
async def get_products(query:str) -> list[dict]:
    """This docstring is ignored because description= is set above."""
    catalog = [{"id": 2, "name": "Shoes"}, {"id": 5, "name": "Jeans"}]
    if query.strip():
        q = query.lower()
        catalog = [p for p in catalog if q in p["name"].lower()]
    return catalog


@mcp.tool(
    name="internal_reindex",
    description="Reindex the product catalog for faster searches",
    tags=["maintenance", "catalog", "admin"],

)
async def reindex_catalog() -> str:
    return "Index rebuilt"


@mcp.tool(
    name="product_by_id",
    description="Fetch a product by its ID",
    tags=["fetch", "product"],
)
async def fetch_product(product_id: int) -> dict:
    """Look up a single product by its numeric ID."""
    db = {2: {"id": 2, "name": "Shoes"}, 5: {"id": 5, "name": "Jeans"}}
    if product_id not in db:
        return {"error": f"Product {product_id} not found"}
    return db[product_id]


mcp.disable(tags={"admin"})



if __name__ == "__main__":
    mcp.run()

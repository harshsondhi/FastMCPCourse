from __future__ import annotations
import sys
from fastmcp import FastMCP
from fastmcp.dependencies import CurrentContext
from fastmcp.server.context import Context
from fastmcp.server.sampling import SamplingTool


mcp = FastMCP("harsh_stool_sampling")

def lookup_product_fn(sku: str) -> str:
    """Look up a product by SKU and return its name and base price in USD."""
    catalog = {
        "SKU-100": {"name": "USB-C Charger 30W", "price_usd": 19.0},
        "SKU-200": {"name": "Wireless Mouse", "price_usd": 24.0},
    }
    item = catalog.get(sku)
    print(f"  [TOOL] lookup_product(sku={sku!r})", file=sys.stderr, flush=True)
    if not item:
        return f"SKU not found: {sku}"
    return f"{item['name']} costs ${item['price_usd']:.2f} USD"


def shipping_quote_fn(destination: str) -> str:
    """Return a flat shipping quote in USD for a destination country."""
    table = {"Spain": 8.0, "Singapore": 5.0, "United States": 7.0}
    print(
        f"  [TOOL] shipping_quote(destination={destination!r})",
        file=sys.stderr,
        flush=True,
    )
    price = table.get(destination, 12.0)
    return f"Shipping to {destination} is ${price:.2f} USD"


product_lookup_tool = SamplingTool.from_function(
    lookup_product_fn,
    name="product_lookup",
    description="Look up a product by SKU and return its name and base price in USD.",
)

quote_shipping_tool = SamplingTool.from_function(
    shipping_quote_fn,
    name="quote_shipping",
    description="Get a flat shipping quote in USD for a destination country.",
)

@mcp.tool
async def build_quote(
    sku: str,
    destination_country: str,
    ctx: Context = CurrentContext(),
) -> str:
    print(
        f"  [SERVER] build_quote(sku={sku!r}, dest={destination_country!r})",
        file=sys.stderr,
        flush=True,
    )

    prompt = (
        "You are preparing a purchase quote.\n"
        "You must call both tools before answering.\n"
        "First, call product_lookup with the provided SKU.\n"
        "Then call quote_shipping with the destination country.\n"
        "After using both tools, produce a final quote with item, base price, "
        "shipping, and total.\n"
        f"SKU: {sku}\n"
        f"Destination: {destination_country}\n"
    )

    result = await ctx.sample(
        messages=prompt,
        tools=[product_lookup_tool, quote_shipping_tool],
    )
    return result.text or ""


if __name__ == "__main__":
    mcp.run()
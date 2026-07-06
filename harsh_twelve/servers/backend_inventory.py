from __future__ import annotations

import sys

from fastmcp import FastMCP

mcp = FastMCP("Inventory Backend (stdio)")


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


@mcp.tool
def stock_level(sku: str) -> dict:
    log(f"  [INVENTORY-STDIO] stock_level(sku={sku!r}) — handler in subprocess")
    return {"sku": sku, "units": 42, "warehouse": "west"}


@mcp.tool
def warehouse_ping() -> str:
    log("  [INVENTORY-STDIO] warehouse_ping() — subprocess alive")
    return "inventory stdio backend ok"


if __name__ == "__main__":
    mcp.run()
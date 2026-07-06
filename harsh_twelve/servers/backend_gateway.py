from __future__ import annotations

import sys
from pathlib import Path

from fastmcp import FastMCP
from fastmcp.server import create_proxy

HERE = Path(__file__).resolve().parent
INVENTORY_SCRIPT = HERE / "backend_inventory.py"
CATALOG_URL = "http://127.0.0.1:8101/mcp"

mcp = FastMCP("Proxy Gateway")


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


# --- local tools (handled in THIS process, never forwarded) --------------------


@mcp.tool
def gateway_status() -> str:
    log("  [GATEWAY] gateway_status() — local handler, NOT forwarded")
    return "gateway is running"


@mcp.tool
def routing_map() -> dict:
    """Explain which tools live where — useful for debugging composition."""
    log("  [GATEWAY] routing_map() — local diagnostics")
    return {
        "local_tools": ["gateway_status", "routing_map"],
        "catalog_http": {
            "namespace": "catalog",
            "backend": CATALOG_URL,
            "tools": ["catalog_search", "catalog_quote_of_the_day"],
            "mount_style": "create_proxy(url_string)",
        },
        "inventory_stdio": {
            "namespace": "inventory",
            "backend": str(INVENTORY_SCRIPT),
            "tools": ["inventory_stock_level", "inventory_warehouse_ping"],
            "mount_style": "create_proxy(file_path) → stdio subprocess",
        },
        "wire_protocol": "client sees ONE flat tool list on the gateway",
    }


# --- proxied backends ----------------------------------------------------------


log("  [PROXY-CATALOG] mounting HTTP catalog backend")
catalog_proxy = create_proxy(CATALOG_URL)
mcp.mount(catalog_proxy, namespace="catalog")

log(f"  [PROXY-INVENTORY] mounting stdio inventory backend: {INVENTORY_SCRIPT.name}")
inventory_proxy = create_proxy(str(INVENTORY_SCRIPT))
mcp.mount(inventory_proxy, namespace="inventory")


if __name__ == "__main__":
    mcp.run()

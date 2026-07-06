from __future__ import annotations

import asyncio
import sys
from typing import Any

from fastmcp import FastMCP
from fastmcp.server.middleware.caching import CallToolSettings, ResponseCachingMiddleware

mcp = FastMCP(name="harsh_caching")

# Proof counter — increments ONLY when the Python handler actually executes
_handler_calls: dict[str, int] = {"lookup_inventory": 0, "adjust_inventory": 0}

# Simulated inventory DB
_INVENTORY: dict[str, int] = {"sku-100": 42, "sku-200": 7}


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)
    
    
mcp.add_middleware(
    ResponseCachingMiddleware(
        call_tool_settings=CallToolSettings(
            ttl=5,
            # Explicit allowlist — safer than caching everything by default
            included_tools={"lookup_inventory"},
        )
    )
)    
    
    
@mcp.tool
async def lookup_inventory(sku: str) -> dict[str, Any]:
    """
    READ path — cached. Watch _handler_calls stay at 1 on repeated identical calls.
    """
    _handler_calls["lookup_inventory"] += 1
    call_no = _handler_calls["lookup_inventory"]
    log(f"  [HANDLER] lookup_inventory({sku!r}) — execution #{call_no} (MISS if >1 on repeat)")
    await asyncio.sleep(1.2)  # simulate warehouse API latency
    qty = _INVENTORY.get(sku, 0)
    return {"sku": sku, "quantity": qty, "source": "warehouse-api", "handler_execution": call_no}    


@mcp.tool
async def adjust_inventory(sku: str, delta: int) -> dict[str, Any]:
    _handler_calls["adjust_inventory"] += 1
    _INVENTORY[sku] = _INVENTORY.get(sku, 0) + delta
    log(f"  [HANDLER] adjust_inventory({sku!r}, {delta:+d}) — always executes")
    return {"sku": sku, "new_quantity": _INVENTORY[sku]}


@mcp.tool
async def cache_diagnostics() -> dict[str, any]:
    """Compare handler executions vs total client attempts in your client script."""
    return {
        "handler_calls": dict(_handler_calls),
        "live_inventory": dict(_INVENTORY),
        "hint": "lookup count stays 1 on cache HIT; adjust always increments",
    }
    
    
if __name__ == "__main__":
    mcp.run()    

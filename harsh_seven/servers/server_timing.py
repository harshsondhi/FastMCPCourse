from __future__ import annotations

import asyncio
import sys
import time
from typing import Any

from fastmcp import FastMCP
from fastmcp.server.middleware import Middleware, MiddlewareContext

mcp = FastMCP("harsh_server_timing")


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


class TimingMiddleware(Middleware):
    async def on_call_tool(self, context: MiddlewareContext, call_next):
        started = time.perf_counter()
        result = await call_next(context)
        elapsed_ms = (time.perf_counter() - started) * 1000
        log(f"  [TIMING] tool={context.message.name!r} took {elapsed_ms:.1f}ms")
        return result


mcp.add_middleware(TimingMiddleware())


@mcp.tool
async def health_ping() -> str:
    """Fast baseline — no I/O."""
    log("  [HANDLER] health_ping")
    return "pong"


@mcp.tool
async def fetch_dashboard(tenant_id: str) -> dict[str, Any]:
    """Slow aggregate — simulates ~1.2s of parallel data fetching."""
    log(f"  [HANDLER] fetch_dashboard for {tenant_id!r}")
    await asyncio.sleep(1.2)
    return {
        "tenant_id": tenant_id,
        "active_users": 42,
        "events_today": 1837,
        "alerts": 0,
    }


if __name__ == "__main__":
    mcp.run()

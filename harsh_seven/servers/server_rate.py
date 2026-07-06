from __future__ import annotations

import sys
import time
from typing import Any

from fastmcp import FastMCP
from fastmcp.server.middleware import Middleware, MiddlewareContext
from fastmcp.server.middleware.rate_limiting import RateLimitingMiddleware


mcp = FastMCP(name="harsh-rate-limiting")

_executions = 0
_rejected_by_middleware = 0

def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)



class RejectionCounterMiddleware(Middleware):
    """Outer layer — counts how often rate limiter short-circuits."""

    async def on_call_tool(self, context: MiddlewareContext, call_next):
        global _rejected_by_middleware
        try:
            return await call_next(context)
        except Exception:
            _rejected_by_middleware += 1
            log(f"  [RATE-AUDIT] rejected call to {context.message.name!r}")
            raise
        
        
mcp.add_middleware(RejectionCounterMiddleware())
mcp.add_middleware(RateLimitingMiddleware(max_requests_per_second=2.0, burst_capacity=4))            


@mcp.tool
async def ingest_webhook(event_type: str, payload_id: str) -> dict[str, Any]:
    """
    Simulates webhook ingestion — expensive DB write on every execution.
    If this logs during a burst, rate limiting failed.
    """
    global _executions
    _executions += 1
    log(f"  [HANDLER] ingest_webhook #{_executions} type={event_type!r} id={payload_id!r}")
    return {
        "accepted": True,
        "execution_number": _executions,
        "ingested_at": time.time(),
    }


@mcp.tool
async def rate_limit_diagnostics() -> dict[str, int]:
    """Compare handler executions vs total client attempts in your client script."""
    return {
        "handler_executions": _executions,
        "middleware_rejections_observed": _rejected_by_middleware,
    }


if __name__ == "__main__":
    mcp.run()

from __future__ import annotations

import sys

from fastmcp import FastMCP
from fastmcp.dependencies import CurrentContext
from fastmcp.server.context import Context
from fastmcp.server.lifespan import lifespan


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)
    
    

@lifespan
async def db_lifespan(server: FastMCP):
    log("  [LIFE] db_lifespan STARTUP — open connection pool")
    pool = {"driver": "sqlite", "open": True, "queries": 0}
    try:
        yield {"db": pool}
    finally:
        pool["open"] = False
        log("  [LIFE] db_lifespan SHUTDOWN — close connection pool")


@lifespan
async def metrics_lifespan(server: FastMCP):
    log("  [LIFE] metrics_lifespan STARTUP")
    metrics = {"tool_calls": 0}
    try:
        yield {"metrics": metrics}
    finally:
        log(f"  [LIFE] metrics_lifespan SHUTDOWN — total calls={metrics['tool_calls']}")
        
        
mcp = FastMCP("harsh_server_lifespan", lifespan=db_lifespan | metrics_lifespan)


@mcp.tool
async def get_server_state(ctx: Context = CurrentContext()) -> dict:
    """Read + mutate process-wide state from lifespan_context."""
    db = ctx.lifespan_context["db"]
    metrics = ctx.lifespan_context["metrics"]

    db["queries"] += 1
    metrics["tool_calls"] += 1

    log(f"  [HANDLER] queries={db['queries']} tool_calls={metrics['tool_calls']}")
    return {
        "db_open": db["open"],
        "queries_since_startup": db["queries"],
        "tool_calls_since_startup": metrics["tool_calls"],
        "lifespan_keys": sorted(ctx.lifespan_context.keys()),
    }


@mcp.tool
async def lifespan_diagnostics(ctx: Context = CurrentContext()) -> dict:
    """Expose how lifespan_context is shaped after merge."""
    return {
        "keys": sorted(ctx.lifespan_context.keys()),
        "snapshot": {
            k: dict(v) if isinstance(v, dict) else v
            for k, v in ctx.lifespan_context.items()
        },
    }


if __name__ == "__main__":
    mcp.run()
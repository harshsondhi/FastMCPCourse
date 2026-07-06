from __future__ import annotations

import asyncio
import sys

from fastmcp import FastMCP
from fastmcp.dependencies import CurrentContext
from fastmcp.server.context import Context


mcp = FastMCP("harsh_server_progress")


def log(msg: str) -> None:  
    print(msg, file=sys.stderr, flush=True)
    
@mcp.tool
async def process_items(items: list[str], ctx: Context = CurrentContext()) -> dict:
    total = len(items)
    results: list[str] = []

    log(f"  [SERVER] process_items count={total}")
    for i, item in enumerate(items):
        await ctx.report_progress(
            progress=i,
            total=total,
            message=f"processing {item}",
        )
        await asyncio.sleep(0.15)
        results.append(item.upper())

    await ctx.report_progress(
        progress=total,
        total=total,
        message="processing complete",
    )
    return {"processed": len(results), "results": results}


@mcp.tool
async def indeterminate_job(steps: int, ctx: Context = CurrentContext()) -> str:
    """Progress without a meaningful total — client handler must handle total=None."""
    for i in range(steps):
        await ctx.report_progress(progress=float(i + 1), total=None, message=f"tick {i + 1}")
        await asyncio.sleep(0.1)
    return f"finished {steps} ticks"


if __name__ == "__main__":
    mcp.run()    
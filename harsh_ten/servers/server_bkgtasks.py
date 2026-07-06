from __future__ import annotations

import sys
import asyncio
from pathlib import Path
from datetime import timedelta

from fastmcp import FastMCP, Client
from fastmcp.dependencies import Progress
from fastmcp.server.tasks import TaskConfig


mcp = FastMCP(name="harsh_server_bkgtasks")

def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)
    
    
    
@mcp.tool(task=TaskConfig(mode="optional", poll_interval=timedelta(seconds=1)))
async def slow_counter(steps:int,progress: Progress = Progress()) -> str:  
    """Works sync OR as a background task (mode=optional)."""
    log(f"  [TASK] slow_counter starting steps={steps}")
    await progress.set_total(steps)

    for i in range(steps):
        await asyncio.sleep(0.4)
        await progress.set_message(f"Step {i + 1} of {steps}")
        await progress.increment()
        log(f"  [TASK] progress {i + 1}/{steps}")

    log("  [TASK] slow_counter completed")
    return f"Counted to {steps}"  

@mcp.tool(task=TaskConfig(mode="required", poll_interval=timedelta(seconds=1)))
async def required_batch(items:int,progress: Progress = Progress()) -> str:  
    """Works sync OR as a background task (mode=required)."""
    log(f"  [TASK] required_batch starting items={items}")
    await progress.set_total(items)

    for i in range(items):
        await asyncio.sleep(0.4)
        await progress.set_message(f"Processing item {i + 1} of {items}")
        await progress.increment()
        log(f"  [TASK] progress {i + 1}/{items}")

    log("  [TASK] required_batch completed")
    return f"Processed {items} items"



@mcp.tool
def task_modes() -> dict:
    """Document TaskConfig modes for the client."""
    return {
        "slow_counter": "optional — sync or task=True",
        "required_batch": "required — must use task=True",
        "normal tools": "forbidden — task=True would error",
    }


if __name__ == "__main__":
    mcp.run()
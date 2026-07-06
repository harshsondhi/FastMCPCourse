"""
S11 Deep Dive — Logging Handler (server → client notifications)
================================================================

HIDDEN CONCEPT: ctx.debug/info/warning/error are REVERSE RPC log notifications.

Normal tool flow:
  Client ──tools/call──► Server ──► return ToolResult

Logging flow (DURING tool execution):
  Server tool ──ctx.info(...)──► notifications/message ──► client log_handler

The tool keeps running — logs are side-channel updates, not the final answer.
Without log_handler, logs may only appear on server stderr.

LogMessage fields (client handler receives):
  message.level   — debug | info | warning | error
  message.data    — {"msg": "...", "extra": {...}}
  message.logger  — optional logger name

Run:
    uv run python servers/server_logging_handler.py
"""

from __future__ import annotations

import sys

from fastmcp import FastMCP
from fastmcp.dependencies import CurrentContext
from fastmcp.server.context import Context

mcp = FastMCP(name="harsh-s11-logging")


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


@mcp.tool
async def process_item(item_id: int, ctx: Context = CurrentContext()) -> dict:
    """Emit every log level so the client handler can classify them."""
    await ctx.debug("Starting item processing", extra={"item_id": item_id, "phase": "start"})

    if item_id < 0:
        await ctx.error("Invalid item id — rejecting", extra={"item_id": item_id})
        log("  [SERVER] rejected invalid item (also logged via ctx.error)")
        return {"status": "error", "item_id": item_id, "reason": "negative id"}

    if item_id == 0:
        await ctx.warning("Item id is zero — proceeding with caution", extra={"item_id": item_id})

    await ctx.info("Item processed successfully", extra={"item_id": item_id, "phase": "done"})
    return {"status": "ok", "item_id": item_id}


@mcp.tool
async def logging_map(ctx: Context = CurrentContext()) -> dict:
    """Document the logging channel for power users."""
    return {
        "channel": "notifications/message during tools/call",
        "client_slot": "Client(log_handler=...)",
        "server_api": ["ctx.debug", "ctx.info", "ctx.warning", "ctx.error"],
        "this_request_id": ctx.request_id,
        "note": "final ToolResult is separate from streamed logs",
    }


if __name__ == "__main__":
    mcp.run()

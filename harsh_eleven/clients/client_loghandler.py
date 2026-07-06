from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client
from fastmcp.client.logging import LogMessage

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_loghandler.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def log_handler(message: LogMessage) -> None:
    """Receives server log notifications DURING tool execution."""
    level = message.level.upper()
    msg = message.data.get("msg", "")
    extra = message.data.get("extra")
    logger = message.logger or "mcp.server"
    suffix = f" | extra={extra}" if extra else ""
    print(f"  [LOG AT CLIENT -->>{level}] -->>({logger}) {msg}{suffix}")
    
    
    
async def main() -> None:
    print("=" * 60)
    print("S11: Log Handler — receive server logs DURING tool execution")
    print("=" * 60)
    print("Watch STDERR for [LOG] lines.\n")

    client = Client(SERVER, log_handler=log_handler)

    async with client:
        section("item_id=1 — debug + info")
        ok = await client.call_tool("process_item", {"item_id": 1})
        print(f"  ToolResult: {ok.data}")

        section("item_id=0 — warning path")
        zero = await client.call_tool("process_item", {"item_id": 0})
        print(f"  ToolResult: {zero.data}")

        section("item_id=-1 — error path")
        bad = await client.call_tool("process_item", {"item_id": -1})
        print(f"  ToolResult: {bad.data}")

        section("logging_map — mental model")
        mapping = await client.call_tool("logging_map", {})
        for key, value in mapping.data.items():
            print(f"  {key}: {value}")

        print("""
  Key concepts:
    ctx.info/debug/warning/error — sent mid-tool-call, not in ToolResult
    Client(log_handler=...)      — your function receives LogMessage objects
    message.data["extra"]        — structured metadata from the server
    ToolResult vs logs           — answer vs side-channel telemetry
        """)


if __name__ == "__main__":
    asyncio.run(main())
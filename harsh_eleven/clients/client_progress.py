from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_progress.py"

def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def default_progress_handler(
    progress: float,
    total: float | None,
    message: str | None,
) -> None:
    if total:
        pct = (progress / total) * 100
        print(f"  [CLIENT PROGRESS default] {pct:.0f}% ({int(progress)}/{int(total)}) {message or ''}")
    else:
        print(f"  [CLIENT PROGRESS default] {progress} (no total) {message or ''}")


async def override_progress_handler(
    progress: float,
    total: float | None,
    message: str | None,
) -> None:
    print(f"  [CLIENT PROGRESS override] {progress}/{total} — {message}")
    
    

async def main() -> None:
    print("=" * 60)
    print("S11: Progress Handler — streamed updates during tools/call")
    print("=" * 60)

    client = Client(SERVER, progress_handler=default_progress_handler)

    async with client:
        section("Session default progress_handler")
        result = await client.call_tool(
            "process_items",
            {"items": ["alpha", "beta", "gamma"]},
        )
        print(f"  ToolResult: {result.data}")

        section("Per-call progress_handler override")
        result2 = await client.call_tool(
            "process_items",
            {"items": ["one", "two"]},
            progress_handler=override_progress_handler,
        )
        print(f"  ToolResult: {result2.data}")

        section("Indeterminate progress (total=None)")
        tick = await client.call_tool("indeterminate_job", {"steps": 3})
        print(f"  ToolResult: {tick.data}")

        print("""
  Key concepts:
    ctx.report_progress(...)     — reverse RPC during tool execution
    Client(progress_handler=...) — session default handler
    call_tool(..., progress_handler=...) — overrides for one call only
    total=None                   — handler must not assume percent math
        """)


if __name__ == "__main__":
    asyncio.run(main())    

"""
Client 01 — Hook dispatch (message → request → operation)
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_custom.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S8: Hook Dispatch — message → request → call_tool")
    print("=" * 60)
    print("Watch STDERR for hook firing order.\n")

    client = Client(SERVER)

    async with client:
        section("Single tools/call — three hooks fire in order")
        r = await client.call_tool("greet", {"name": "Alice"})
        print(f"  Result: {r.data}")

        section("list_tools also flows through on_message + on_request")
        tools = await client.list_tools()
        print(f"  Tools: {[t.name for t in tools]}")
        print("""
  Hidden concepts:
    on_message      — catch-all; sees initialize, list_tools, call_tool, ...
    on_request      — subset: messages that expect a response
    on_call_tool    — narrowest: only tools/call operations
        """)


if __name__ == "__main__":
    asyncio.run(main())

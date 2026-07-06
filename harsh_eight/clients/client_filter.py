
from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client
from fastmcp.exceptions import ToolError

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_filter.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S8: RBAC Filtering — hide in list + block on call")
    print("=" * 60)
    print("Watch STDERR for [FILTER] lines.\n")

    client = Client(SERVER)

    async with client:
        section("list_tools — delete_all hidden for role=user")
        tools = await client.list_tools()
        print(f"  Visible: {[t.name for t in tools]}")

        section("status — allowed")
        print(f"  {(await client.call_tool('status', {})).data}")

        section("delete_user — blocked even if client guesses name")
        try:
            await client.call_tool("delete_user", {})
        except ToolError as e:
            print(f"  ToolError: {e}")

        print("""
  Hidden concepts:
    list_tools filter  — discovery-time hiding
    call_tool block    — invocation-time enforcement
    context.fastmcp_context.fastmcp.get_tool() — read tool metadata (tags)
        """)


if __name__ == "__main__":
    asyncio.run(main())

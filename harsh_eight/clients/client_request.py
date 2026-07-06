
from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_request.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S8: Request Mutation — middleware injects missing args")
    print("=" * 60)
    print("Watch STDERR for [INJECT] and [HANDLER] lines.\n")

    client = Client(SERVER)

    async with client:
        section("multiply without b — middleware injects b=1")
        r = await client.call_tool("multiply", {"a": 7})
        print(f"  7 * 1 = {r.data}")
        
        
        section("multiply without a — middleware injects a=1")
        r = await client.call_tool("multiply", {"b": 7})
        print(f"  7 * 1 = {r.data}")

        section("search without limit — middleware injects limit=10")
        r = await client.call_tool("search", {"query": "fastmcp"})
        print(f"  {r.data}")

        print("""
  Hidden concepts:
    context.message.arguments is mutable dict
    Handler receives injected values as if client sent them
    Use for defaults, normalization, or server-side enrichment
        """)


if __name__ == "__main__":
    asyncio.run(main())

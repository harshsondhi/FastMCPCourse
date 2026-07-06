
from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_response.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S8: Response Mutation — enrich ToolResult after handler")
    print("=" * 60)
    print("Watch STDERR for [ANNOTATE] line.\n")

    client = Client(SERVER)

    async with client:
        section("compute(21) — handler returns 42, middleware adds metadata")
        r = await client.call_tool("compute", {"x": 21})
        print(f"  data:          {r.data}")
        print(f"  structured:    {r.structured_content}")

        print("""
  Hidden concepts:
    call_next() returns ToolResult (not raw Python value)
    result.structured_content is mutable post-handler
    Client sees enriched payload transparently
        """)


if __name__ == "__main__":
    asyncio.run(main())
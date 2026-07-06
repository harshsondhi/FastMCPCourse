

from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_state.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S6 DEEP DIVE: Session State")
    print("=" * 60)

    client = Client(SERVER)

    async with client:
        section("Same session — state accumulates")
        for tool in ("initiate_visist", "increment_visits", "increment_visits", "end_visit"):
            result = await client.call_tool(tool, {})
            print(f"  {tool}: {result.data}")

        section("New session — counter resets")
        result = await client.call_tool("increment_visits", {})
        print(f"  increment_visits (no initiate_visist): {result.data}")
        print("  ↑ visitor defaults to 'anonymous' because state was cleared")


if __name__ == "__main__":
    asyncio.run(main())


from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_metadata.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S5 DEEP DIVE: Metadata & Registration")
    print("=" * 60)

    client = Client(SERVER)

    async with client:
        section("Catalog — explicit names override function names")
        for p in await client.list_prompts():
            title = getattr(p, "title", None)
            print(f"  {p.name}")
            if title:
                print(f"    title={title}")
            print(f"    description={p.description}")

        section("write_greeting — decorator metadata (async handler)")
        r = await client.get_prompt(
            "write_greeting",
            {"name": "Alex", "tone": "formal"},
        )
        print(f"  {r.messages[0].content.text}")

        section("write_farewell — class method via add_prompt()")
        r = await client.get_prompt(
            "write_farewell",
            {"name": "Jordan", "reason": "moving to a new role"},
        )
        print(f"  {r.messages[0].content.text}")


if __name__ == "__main__":
    asyncio.run(main())

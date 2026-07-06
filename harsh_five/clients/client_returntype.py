
from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_returntype.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


def dump_messages(result, show_meta: bool = False) -> None:
    for i, msg in enumerate(result.messages):
        text = msg.content.text
        preview = text[:90].replace("\n", " ")
        print(f"  [{i}] {msg.role}: {preview}…")
    if show_meta and result.meta:
        print(f"  meta: {result.meta}")


async def main() -> None:
    print("=" * 60)
    print("S5 DEEP DIVE: Prompt Return Types")
    print("=" * 60)

    client = Client(SERVER)

    async with client:
        section("str → single user message")
        r = await client.get_prompt("clarification_request", {"topic": "blue/green deploy"})
        dump_messages(r)

        section("list[Message] → multi-turn starter")
        r = await client.get_prompt("design_feedback", {"component": "login form"})
        dump_messages(r)
        print("\n  Tip: assistant pre-fill steers the model's next reply")

        section("PromptResult → messages + meta")
        r = await client.get_prompt(
            "incident_triage",
            {"severity": "P1", "service": "payments-api"},
        )
        dump_messages(r, show_meta=True)


if __name__ == "__main__":
    asyncio.run(main())

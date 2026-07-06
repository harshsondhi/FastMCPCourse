from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_multiturn.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S5 DEEP DIVE: Multi-Turn & Few-Shot")
    print("=" * 60)

    client = Client(SERVER)

    async with client:
        section("Few-shot SQL assistant — 5 messages on the wire")
        r = await client.get_prompt("sql_assistant", {"dialect": "PostgreSQL"})
        for i, msg in enumerate(r.messages):
            text = msg.content.text.replace("\n", " ")
            print(f"  [{i}] {msg.role}: {text[:70]}…")

        section("Support escalation — PromptResult with workflow meta")
        r = await client.get_prompt(
            "support_escalation",
            {"customer": "Acme Corp", "ticket_id": "TKT-8842"},
        )
        
        print(r.messages)
        print(f"  messages: {len(r.messages)}")
        print(f"  meta: {r.meta}")
        print(f"\n  Last user message:\n  {r.messages[-1].content.text}")


if __name__ == "__main__":
    asyncio.run(main())

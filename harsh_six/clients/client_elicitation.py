"""
Client 05 — Elicitation
=======================

BEGINNER GUIDE
--------------
Elicitation lets the SERVER ask the USER questions mid-tool-call.
The client provides elicitation_handler to collect answers.

Three user actions:
  type an answer + Enter  → accept
  Enter with empty input  → decline (server may use defaults)
  type 'cancel'           → cancel (tool aborts)

Run:
    uv run python clients/client_05_elicitation.py

Non-interactive (for run_tour.py):
    uv run python clients/client_05_elicitation.py --auto
"""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from fastmcp import Client
from fastmcp.client.elicitation import ElicitResult

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_elicitation.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


def make_handler(auto: bool):
    answers = iter(["sprint planning", "45"])

    async def interactive_handler(message, response_type, params, context):
        print(f"\n  [SERVER ASKS] {message}")
        if auto:
            ans = next(answers, "")
            print(f"  [AUTO ANSWER] {ans!r}")
            if response_type is int:
                return response_type(value=int(ans))
            return response_type(value=ans)

        print("  (Enter to decline, 'cancel' to abort)")
        user_input = input("  > ").strip()
        if user_input.lower() == "cancel":
            return ElicitResult(action="cancel")
        if user_input == "":
            return ElicitResult(action="decline")
        if response_type is int:
            return response_type(value=int(user_input))
        return response_type(value=user_input)

    return interactive_handler


async def main(auto: bool = False) -> None:
    print("=" * 60)
    print("S6 DEEP DIVE: Elicitation")
    print("=" * 60)

    client = Client(
        SERVER,
        elicitation_handler=make_handler(auto),
    )

    async with client:
        section("plan_meeting — server pauses twice to ask questions")
        result = await client.call_tool("plan_meeting", {})
        print(f"\n  FINAL: {result.data}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--auto", action="store_true", help="Use canned answers")
    args = parser.parse_args()
    asyncio.run(main(auto=args.auto))

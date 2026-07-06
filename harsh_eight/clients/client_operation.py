"""
Client 02 — Operation hooks (tools, resources, prompts)
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_operation.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S8: Operation Hooks — one hook per MCP method")
    print("=" * 60)
    print("Watch STDERR for method-specific hook names.\n")

    client = Client(SERVER)

    async with client:
        section("tools/call → on_call_tool")
        print(f"  add(3,4) = {(await client.call_tool('add', {'a': 3, 'b': 4})).data}")

        section("resources/read → on_read_resource")
        content = await client.read_resource("demo://data")
        print(f"  Resource: {content[0].text if content else 'empty'}")

        section("prompts/get → on_get_prompt")
        prompt = await client.get_prompt("demo_prompt")
        print(f"  Prompt messages: {len(prompt.messages)}")

        print("""
  Hidden concepts:
    Each MCP method maps to exactly one operation hook
    on_initialize fires once per client session (before any tool call)
    __call__ on Middleware = single raw wrapper for ALL methods
        """)


if __name__ == "__main__":
    asyncio.run(main())


from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_main.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S12: Mounting — one endpoint, many sources")
    print("=" * 60)
    print("Watch STDERR: [MOUNT] [LOCAL]\n")

    async with Client(SERVER) as client:
        section("Merged tool list (flat names, namespace prefix)")
        tools = await client.list_tools()
        for tool in tools:
            print(f"  {tool.name}")

        section("Call mounted tool — math_add (was `add` on sub-server)")
        result = await client.call_tool("math_add", {"a": 2, "b": 3})
        print(f"  math_add → {result.data}")

        section("Call mounted tool — math_multiply")
        result = await client.call_tool("math_multiply", {"a": 4, "b": 5})
        print(f"  math_multiply → {result.data}")

        section("Call parent LocalProvider tool — echo")
        result = await client.call_tool("echo", {"text": "hello"})
        print(f"  echo → {result.data}")

    print("""
  Key concepts:
    mount(child, namespace="math")  → tools become math_<name>
    Clients never see nested servers — only a flat tool list
    Without namespace, name collisions: last mount wins
        """)


if __name__ == "__main__":
    asyncio.run(main())

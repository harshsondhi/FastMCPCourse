from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "server" / "server_errorhandelling.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def call_and_print(client: Client, name: str, args: dict) -> None:
    print(f"\n  call_tool({name!r}, {args})")
    try:
        result = await client.call_tool(name, args)
        print(f"  ✓ .data = {result.data}")
    except Exception as exc:
        print(f"  ✗ {type(exc).__name__}")
        msg = exc.args[0] if exc.args else str(exc)
        print(f"    message: {msg[:200]}")


async def main() -> None:
    print("=" * 60)
    print("S3 DEEP DIVE: Error Handling")
    print("=" * 60)

    client = Client(SERVER)

    async with client:
        section("Success path")
        await call_and_print(client, "divide", {"a": 10, "b": 4})

        section("ToolError — division by zero")
        await call_and_print(client, "divide", {"a": 2, "b": 0})

        section("ToolError — business rules")
        await call_and_print(client, "withdraw", {"account_id": 1, "amount": 200})
        await call_and_print(client, "withdraw", {"account_id": 99, "amount": 10})

        section("Validation error — wrong types")
        await call_and_print(client, "divide", {"a": "foo", "b": "bar"})

        section("Unexpected error — RuntimeError")
        await call_and_print(client, "risky_operation", {"should_fail": True})


if __name__ == "__main__":
    asyncio.run(main())

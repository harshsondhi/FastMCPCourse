"""
Client 05 — Resource Error Handling
=====================================

WHAT HAPPENS UNDER THE HOOD
---------------------------
  read_resource() failure paths:
    ResourceError     → intentional message for the client
    ValueError, etc.  → wrapped as resource read failure
    Template + bad param → ResourceError from business logic

Compare with tools: ToolError for call_tool(), ResourceError for read_resource().

Run:
    uv run python clients/client_05_resource_error.py
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_error.py"



def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def read_and_report(client: Client, uri: str) -> None:
    print(f"\n  read_resource({uri!r})")
    try:
        blocks = await client.read_resource(uri)
        text = getattr(blocks[0], "text", blocks[0])
        print(f"  ✓ success: {text!r:.100}")
    except Exception as exc:
        print(f"  ✗ {type(exc).__name__}")
        msg = exc.args[0] if exc.args else str(exc)
        print(f"    message: {msg[:200]}")


async def main() -> None:
    print("=" * 60)
    print("S4 DEEP DIVE: Resource Error Handling")
    print("=" * 60)

    client = Client(SERVER)

    async with client:
        section("Happy path")
        await read_and_report(client, "demo://ok")

        section("ResourceError — controlled message")
        await read_and_report(client, "demo://resource-error")

        section("Python exception — uncontrolled")
        await read_and_report(client, "demo://python-error")

        section("Template + business rule ResourceError")
        await read_and_report(client, "files://readme.txt")
        await read_and_report(client, "files://secret.txt")


if __name__ == "__main__":
    asyncio.run(main())

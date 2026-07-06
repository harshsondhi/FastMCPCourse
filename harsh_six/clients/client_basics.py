"""
Client 01 — Context Basics
==========================

BEGINNER GUIDE
--------------
Every tool call gets a fresh Context object. This demo shows:
  1. ctx.info() sends a log line to the client (watch stderr or add log_handler)
  2. show_context_fields returns the "identity card" of this request

Run:
    uv run python clients/client_01_context_basics.py
"""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

import mcp.types
from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_basics.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S6 DEEP DIVE: Context Basics")
    print("=" * 60)

    client = Client(
        SERVER,
        client_info=mcp.types.Implementation(name="harsh-client", version="1.0.0"),
    )

    async with client:
        section("Step 1 — greet() uses ctx.info() on the server")
        print("  (Server logs go to stderr when no log_handler is set)")
        result = await client.call_tool("greet", {"name": "Beginner"})
        print(f"  Tool returned: {result.data}")

        section("Step 2 — show_context_fields: what's on Context?")
        result = await client.call_tool("show_context_fields", {})
        fields = result.data
        print(json.dumps(fields, indent=2))
        print("""
    Key fields:
    request_id  — unique ID for THIS tool call
    client_id   — which MCP client connected
    session_id  — groups multiple calls in one connection
    transport   — how you're connected (usually 'stdio' locally)
    client_meta — extra data YOU send (see client 02)
        """)


if __name__ == "__main__":
    asyncio.run(main())


from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_log.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S7: Observability — built-in log + custom redaction")
    print("=" * 60)
    print("Watch STDERR: [REDACT-AUDIT] masks api_key before LoggingMiddleware.\n")

    client = Client(SERVER)

    async with client:
        section("Tool call with secret field")
        r = await client.call_tool(
            "provision_api_key",
            {"service_name": "payments", "api_key": "sk-live-SECRET123"},
        )
        print(f"  Tool result (safe): {r.data}")

        section("Resource read — separate MCP operation, also logged")
        blocks = await client.read_resource("config://service")
        print(f"  Resource: {blocks[0].text[:60]}...")
        print("""
  Hidden concept:
    LoggingMiddleware logs MCP methods, not just tools
    Custom middleware can redact BEFORE built-in logging runs
        """)


if __name__ == "__main__":
    asyncio.run(main())

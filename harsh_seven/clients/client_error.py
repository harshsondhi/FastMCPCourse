
from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client
from fastmcp.exceptions import ToolError

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_error.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S7: Error Boundaries — middleware vs in-tool handling")
    print("=" * 60)

    client = Client(SERVER)

    async with client:
        # section("Path A — programmer bug → ErrorHandlingMiddleware")
        # try:
        #     await client.call_tool("charge_card", {"account": "unknown-acct", "amount": 50})
        # except ToolError as e:
        #     print(f"  ToolError: {e}")

        # section("Path B — domain error escapes → middleware still catches")
        # try:
        #     await client.call_tool(
        #         "transfer_funds",
        #         {"from_account": "acct-alice", "to_account": "acct-bob", "amount": 9999},
        #     )
        # except ToolError as e:
        #     print(f"  ToolError: {e}")

        section("Path C — same domain rule, tool owns the error shape")
        r = await client.call_tool(
            "safe_transfer",
            {"from_account": "acct-alice", "to_account": "acct-bob", "amount": 9999},
        )
        print(f"  Structured result: {r.data}")
        print("""
  Hidden concept:
    Unhandled exception  → middleware shapes client error
    Handled in tool        → normal tool result (ok: false)
        """)


if __name__ == "__main__":
    asyncio.run(main())

from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_basic.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S7: Middleware Pipeline — audit, auth gate, envelope")
    print("=" * 60)
    print("Watch STDERR for [AUDIT] [AUTH] [ENVELOPE] [HANDLER] tags.\n")

    client = Client(SERVER)

    async with client:
        section("Step 1 — read path allowed (viewer role)")
        r = await client.call_tool("get_customer", {"customer_id": "cust-42"})
        print(f"  {r.data}")

        section("Step 2 — delete blocked WITHOUT running handler (short-circuit)")
        try:
            await client.call_tool("delete_customer", {"customer_id": "cust-42"})
        except Exception as e:
            print(f"  AuthorizationError: {e}")
        print("  STDERR should show [AUTH] DENIED — no [HANDLER] DB delete line")

        section("Step 3 — elevate_session → admin, retry delete")
        await client.call_tool("elevate_session", {"role": "admin"})
        r = await client.call_tool("delete_customer", {"customer_id": "cust-42"})
        print(f"  {r.data}")
        print("  STDERR should show [AUTH] allowed + [HANDLER] DB delete")
        print("""
  Hidden concepts demonstrated:
    context.message.name/arguments — inspected in middleware
    return without call_next()     — auth short-circuit
    call_next() then transform     — envelope timing on success
        """)


if __name__ == "__main__":
    asyncio.run(main())

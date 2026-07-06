"""
Client 06 — Rate limiting (handler never runs when rejected)
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_rate.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S7: Token-bucket rate limiting")
    print("=" * 60)

    client = Client(SERVER)

    async with client:
        section("Burst 10 webhook calls — some rejected before handler")
        ok = blocked = 0
        for i in range(10):
            try:
                await client.call_tool(
                    "ingest_webhook",
                    {"event_type": "order.created", "payload_id": f"evt-{i}"},
                )
                ok += 1
                print(f"  [{i}] accepted")
            except Exception:
                blocked += 1
                print(f"  [{i}] rejected by middleware")
            await asyncio.sleep(0.1)

        await asyncio.sleep(1)  # let token bucket refill before diagnostics call
        diag = await client.call_tool("rate_limit_diagnostics", {})
        print(f"\n  Client view: {ok} ok, {blocked} blocked")
        print(f"  Server proof: {diag.data}")
        print("""
    Hidden concept:
    handler_executions < total attempts → rejections skipped your tool
        """)


if __name__ == "__main__":
    asyncio.run(main())

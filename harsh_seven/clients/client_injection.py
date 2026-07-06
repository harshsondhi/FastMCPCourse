
from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_injection.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S7: Platform injection — ops tools vs business tools")
    print("=" * 60)

    client = Client(SERVER)

    async with client:
        section("Discovery — injected + native tools merged")
        tools = await client.list_tools()
        for t in tools:
            origin = "platform" if t.name in {"health_check", "readiness_check", "metrics_snapshot"} else "app"
            print(f"  [{origin:8}] {t.name}")

        section("Business tool increments metrics counter")
        await client.call_tool("process_invoice", {"invoice_id": "INV-9", "amount": 250.0})

        section("Platform tools (injected via middleware)")
        print(f"  health:    {(await client.call_tool('health_check', {})).data}")
        print(f"  readiness: {(await client.call_tool('readiness_check', {})).data}")
        print(f"  metrics:   {(await client.call_tool('metrics_snapshot', {})).data}")


if __name__ == "__main__":
    asyncio.run(main())

"""
Client 04 — Timing middleware (slow vs fast baseline)
"""

from __future__ import annotations

import asyncio
import time
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_timing.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S7: Timing — wall-clock for full middleware chain")
    print("=" * 60)

    client = Client(SERVER)

    async with client:
        section("Fast baseline — health_ping")
        t0 = time.perf_counter()
        r = await client.call_tool("health_ping", {})
        print(f"  {time.perf_counter() - t0:.3f}s → {r.data}")

        section("Slow aggregate — fetch_dashboard (~1.2s handler)")
        t0 = time.perf_counter()
        r = await client.call_tool("fetch_dashboard", {"tenant_id": "tenant-7"})
        print(f"  {time.perf_counter() - t0:.2f}s → keys={list(r.data.keys())}")
        print("  Compare TimingMiddleware lines in STDERR for both calls")


if __name__ == "__main__":
    asyncio.run(main())

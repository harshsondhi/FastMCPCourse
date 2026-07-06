"""
Client 05 — Cache semantics (HIT skips handler, writes must not cache)
"""

from __future__ import annotations

import argparse
import asyncio
import time
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_caching.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main(full: bool = False) -> None:
    print("=" * 60)
    print("S7: Caching — prove handler skipped on HIT")
    print("=" * 60)

    client = Client(SERVER)

    async with client:
        section("Call 1 — lookup_inventory MISS (handler execution #1)")
        t0 = time.perf_counter()
        r1 = await client.call_tool("lookup_inventory", {"sku": "sku-100"})
        print(f"  {time.perf_counter() - t0:.2f}s → {r1.data}")

        section("Call 2 — same args → HIT (handler count stays 1)")
        t0 = time.perf_counter()
        r2 = await client.call_tool("lookup_inventory", {"sku": "sku-100"})
        print(f"  {time.perf_counter() - t0:.2f}s → handler_execution={r2.data.get('handler_execution')}")

        section("Write — adjust_inventory (never cached)")
        await client.call_tool("adjust_inventory", {"sku": "sku-100", "delta": 10})
        diag = await client.call_tool("cache_diagnostics", {})
        print(f"  Diagnostics: {diag.data}")

        section("Call 3 — lookup after write — STALE if cached (hidden trap!)")
        r3 = await client.call_tool("lookup_inventory", {"sku": "sku-100"})
        print(f"  Cached quantity: {r3.data.get('quantity')}  (live DB has 52)")
        print("""
  Hidden concepts:
    handler_execution stays 1 on HIT — proves handler did not run
    Caching reads after writes → stale data until TTL expires
        """)

        if full:
            section("Wait 5s for TTL expiry → fresh read")
            await asyncio.sleep(5)
            r4 = await client.call_tool("lookup_inventory", {"sku": "sku-100"})
            print(f"  After TTL: quantity={r4.data.get('quantity')} execution=#{r4.data.get('handler_execution')}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    asyncio.run(main(full=args.full))

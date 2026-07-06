"""
Client 08 — Production middleware stack (capstone)
"""

from __future__ import annotations

import asyncio
import time
from pathlib import Path

from fastmcp import Client
from fastmcp.exceptions import ToolError

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_power.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S7: Production stack — trace, cache, errors, injection")
    print("=" * 60)
    print("Watch STDERR for [TRACE] lines and handler execution numbers.\n")

    client = Client(SERVER)

    async with client:
        section("Layer 1 — ops_health (injected, through full stack)")
        print((await client.call_tool("ops_health", {})).data)

        section("Layer 2 — query_analytics MISS then HIT")
        t0 = time.perf_counter()
        r1 = await client.call_tool("query_analytics", {"metric": "latency_p99"})
        print(f"  1st: {time.perf_counter() - t0:.2f}s execution=#{r1.data.get('handler_execution')}")
        t0 = time.perf_counter()
        r2 = await client.call_tool("query_analytics", {"metric": "latency_p99"})
        print(f"  2nd: {time.perf_counter() - t0:.2f}s execution=#{r2.data.get('handler_execution')} (cached)")

        section("Layer 3 — run_report divide-by-zero → ErrorHandlingMiddleware")
        try:
            await client.call_tool("run_report", {"job_type": "divide", "records": 0})
        except ToolError as e:
            print(f"  ToolError: {e}")

        section("Recap")
        print("""
  Order matters:  RateLimit → Trace → Timing → Errors → Log → Cache → Inject
  Cache HIT:      handler_execution number does not increment
  Trace IDs:      correlate middleware layers in STDERR
        """)


if __name__ == "__main__":
    asyncio.run(main())

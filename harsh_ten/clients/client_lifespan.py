"""
Client 02 — Server lifespan (startup / shutdown / composable `|`)

Run:
  uv run python clients/client_02_lifespan.py
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_lifespan.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S10: Lifespan — process-wide startup / shutdown state")
    print("=" * 60)
    print("Watch STDERR: [LIFE] STARTUP before tools, SHUTDOWN after client exits\n")

    client = Client(SERVER)

    async with client:
        section("First call — counter starts at 1")
        first = await client.call_tool("get_server_state", {})
        print(f"  {first.data}")

        section("Second call — same process, counter increments")
        second = await client.call_tool("get_server_state", {})
        print(f"  {second.data}")

        section("lifespan_diagnostics — merged keys from db | metrics")
        diag = await client.call_tool("lifespan_diagnostics", {})
        print(f"  {diag.data}")

    print("\n  Client closed (stdio subprocess teardown)")
    print("""
  Key concepts:
    @lifespan async generator — yield dict becomes ctx.lifespan_context
    lifespan=a | b            — compose; startup L→R, shutdown R→L
    Merged dicts              — both yields appear as top-level keys
    Process-wide state        — survives across tool calls, not per-session
    Note: stdio clients may kill the subprocess before SHUTDOWN logs flush;
          counters above still prove lifespan state is process-wide.
        """)


if __name__ == "__main__":
    asyncio.run(main())

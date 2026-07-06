"""
Client 04 — FileSystemProvider auto-discovery

Run:
  uv run python clients/client_04_filesystem_provider.py
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_filesystem.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S12: FileSystemProvider — tools from disk, not decorators")
    print("=" * 60)
    print("Watch STDERR: [FS] [LOCAL]\n")

    async with Client(SERVER) as client:
        section("Discovered tools (filesystem + inline)")
        tools = await client.list_tools()
        for tool in tools:
            print(f"  {tool.name}")

        section("Filesystem tool — add (from components/math_tools.py)")
        result1 = await client.call_tool("add", {"a": 2, "b": 3})
        print(f"  add → {result1.data}")

        section("Filesystem tool — health_check")
        result2 = await client.call_tool("health_check", {})
        print(f"  health_check → {result2.data}")

        section("Inline LocalProvider — server_identity")
        result3 = await client.call_tool("server_identity", {})
        print(f"  server_identity → {result3.data}")

    print("""
  Key concepts:
    FileSystemProvider(path) imports @tool functions from *.py files
    No mount() needed — discovery happens at server startup
    Mix with providers=[fs] + regular @mcp.tool on same server
        """)


if __name__ == "__main__":
    asyncio.run(main())

from __future__ import annotations

import asyncio
import json
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_access.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S6 DEEP DIVE: Access — Resources & Prompts")
    print("=" * 60)

    client = Client(SERVER)
    
    async with client:
        section("Step 1 — read_resource() returns static data")
        tools = await client.list_tools()
        resources = await client.list_resources()
        prompts = await client.list_prompts()
        print(f"  Tools:     {[t.name for t in tools]}")
        print(f"  Resources: {[r.uri for r in resources]}")
        print(f"  Prompts:   {[p.name for p in prompts]}")
        
        section("Step 2 — Naive client path (3 calls)")
        
        blocks = await client.read_resource("app://product")
        product = json.loads(blocks[0].text)
        direct = await client.get_prompt(
            "write_release_notes",
            {
                "name": product["name"],
                "version": product["version"],
                "tagline": product["tagline"],
            },
        )
        result = await client.call_tool("generate_release_notes", {})
        first = direct.messages[0].content
        text = first.text if hasattr(first, "text") else str(first)
        print(f"  Direct prompt (first 120 chars): {text[:120]}...")
        
        
if __name__ == "__main__":
    asyncio.run(main())        
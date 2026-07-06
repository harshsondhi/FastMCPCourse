
from __future__ import annotations

import asyncio
import json
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "server" / "server_argument.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def call_and_print(client: Client, name: str, args: dict) -> None:
    print(f"\n  call_tool({name!r}, {args})")
    try:
        result = await client.call_tool(name, args)
        print(f"  → .data = {result.data}")
    except Exception as exc:
        print(f"  → {type(exc).__name__}: {exc}")


async def main() -> None:
    print("=" * 60)
    print("S3 DEEP DIVE: Tool Arguments — schemas & validation")
    print("=" * 60)

    client = Client(SERVER)
    
    async with client:
        section("Input schema from list_tools()")
        for tool in await client.list_tools():
            print(f"  {tool.name}: {tool.description}")
            if tool.inputSchema:
                print(json.dumps(tool.inputSchema, indent=4))
                props = tool.inputSchema.get("properties", {})
                print(f"    params: {list(props.keys())}")
                
                
        section("Valid calls")
        await call_and_print(client, "find_products", {"query": "jean", "limit": 5})
        await call_and_print(client, "place_order", {"product_id": 3, "amount": 7})
        await call_and_print(client, "sort_products", {"by": "price", "descending": True})

        section("Validation errors")
        await call_and_print(client, "place_order", {"product_id": 3, "amount": 1})
        await call_and_print(client, "sort_products", {"by": "invalid_field"})    
            
            
            
if __name__ == "__main__":
    asyncio.run(main())            
    
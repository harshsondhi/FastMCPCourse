from __future__ import annotations

import asyncio
import json
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "server" / "server_decorator.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)
    
    
    
    
async def main() -> None:
    print("=" * 60)
    print("S3 DEEP DIVE: @mcp.tool decorator metadata")
    print("=" * 60)

    client = Client(SERVER)
    
    async with client:
        section("list_tools() — what the client (and LLM) sees")
        tools = await client.list_tools()
        tool_names = [t.name for t in tools]
        for tool in tools:
            print(f"  {tool.name}: {tool.description}")
            print(f"\n  name:        {tool.name}")
            print(f"  description: {tool.description}")
            print(f"  tags:        {getattr(tool, 'tags', None)}")
            print(f"  meta:        {getattr(tool, 'meta', None)}")
            icons = getattr(tool, "icons", None)
            if icons:
                print(f"  icons:       {[i.src for i in icons]}")
                
        section("mcp.disable(tags={'admin'}) check")
        print(f"  Visible tool names: {tool_names}")
        print(f"  'internal_reindex' visible? {'internal_reindex' in tool_names}")
        print("  (Should be False — mcp.disable hides admin-tagged tools)")

        section("call_tool('find_products') — decorator name, not get_products")
        result = await client.call_tool("find_products", {"query": "shoe"})
        print(f"  .data → {result.data}")

        section("call_tool('product_by_id') — name override")
        product = await client.call_tool("product_by_id", {"product_id": 2})
        print(f"  .data → {json.dumps(product.data, indent=2)}")        
        
        
if __name__ == "__main__":
    asyncio.run(main())
        
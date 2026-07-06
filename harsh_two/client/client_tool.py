import asyncio
import json
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "server" / "server_tool.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S3 DEEP DIVE: Tools — discovery & invocation")
    print("=" * 60)

    client = Client(SERVER)
    
    async with client:
        section("list_tools() — what the client (and LLM) sees")
        for tool in await client.list_tools():
            print(f"  {tool.name}: {tool.description}")
            if tool.inputSchema:
                props = tool.inputSchema.get("properties", {})
                print(f"    params: {list(props.keys())}")
                
        section("call_tool('get_products', {query: 'shoe'})")
        result = await client.call_tool("get_products", {"query": "shoe"})
        print(f"  .data    → {result.data}")
        print(f"  .content → {[type(c).__name__ for c in result.content]}")

        section("call_tool('product_count') — sync tool, async client")
        count = await client.call_tool("product_count", {})
        print(f"  .data → {count.data}")
        print(f"  .content → {[type(c).__name__ for c in result.content]}")

        section("call_tool('catalog_summary')")
        summary = await client.call_tool("catalog_summary", {})
        print(f"  .data → {json.dumps(summary.data, indent=2)}")
        print(f"  .content → {[type(c).__name__ for c in result.content]}")


if __name__ == "__main__":
    asyncio.run(main())
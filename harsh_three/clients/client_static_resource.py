from __future__ import annotations

import asyncio
import base64
import json
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_staticResources.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S4 DEEP DIVE: Static Resource Types")
    print("=" * 60)

    client = Client(SERVER)
    async with client:
        section("Catalog — all static resources")
        for res in await client.list_resources():
            print(f"  {res.name}: {res.description}")
            print(f"    uri:  {res.uri}")
            print(f"    mime: {getattr(res, 'mimeType', None)}")
            print(f"    size: {getattr(res, 'size', None)} bytes")
        section("End of Catalog")
        
        section("TextResource — resource://hello")
        blocks = await client.read_resource("resource://hello")
        print(blocks)
        print(f"  type: {type(blocks[0]).__name__}")
        print(f"  text: {blocks[0].text!r}")
        
        
        section("BinaryResource — resource://binary")
        blocks = await client.read_resource("resource://binary")
        block = blocks
        
        print(block)
        print(f"  type: {type(block).__name__}")
        if hasattr(block, "blob"):
            raw = base64.b64decode(block.blob)
            print(f"  decoded bytes: {list(raw)}")
    
        section("FileResource — resource://file")
        blocks = await client.read_resource("resource://file")
        print(f"  text:\n{blocks[0].text}")
        section("End of FileResource")
if __name__ == "__main__":
    asyncio.run(main())

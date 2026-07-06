from __future__ import annotations

import asyncio
import sys
from pathlib import Path

# Import the server object (not the script runner)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "servers"))
from server_basics import mcp  # noqa: E402

from fastmcp import Client


async def main() -> None:
    print("=" * 60)
    print("OPTION 2: In-memory transport (FastMCP instance)")
    print("=" * 60)

    client = Client(mcp)
    #await client.connect()
    
    async with client:
        
        city = "New York"
        weather = await client.call_tool("weather_lookup", {"city": city})
        print(f"[HARSH]======>>>>>. Weather in {city}: {weather}")
        
        
        info = await client.call_tool("server_info", {})
        print(f"[HARSH]======>>>>>.  Server info: {info}")
        
        
        print("\n[resources][HARSH]======>>>>>.")
        for resource in await client.list_resources():
            print(f"  {resource}")
            content = await client.read_resource(resource.uri)
            print(f" [HARSH]======>>>>>.   Content: {content}")
            for block in content:
                print(f"  [HARSH]======>>>>>.  Block: {block}")
                
                
        print("\n[resource templates][HARSH]======>>>>>.")
        for template in await client.list_resource_templates():
            print(f"  {template}")

        # Read a concrete instance of the city_fact template
        city_resource = await client.read_resource("resource://cities/Paris")
        print(f"  [HARSH]======>>>>>.  City fact: {city_resource}")


if __name__ == "__main__":
    asyncio.run(main())

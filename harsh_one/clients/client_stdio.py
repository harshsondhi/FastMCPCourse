from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_basics.py"


async def main() -> None:
    print("=" * 60)
    print("OPTION 1: Stdio transport (file path)")
    print("=" * 60)
    
    client = Client(SERVER)
    
    async with client:
        print(f"\nAfter context exit, connected: {client.is_connected()}")
        # Call the weather_lookup tool
        city = "New York"
        weather = await client.call_tool("weather_lookup", {"city": city})
        print(f"[HARSH]======>>>>>. Weather in {city}: {weather}")

        # Call the server_info tool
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

        prompt = await client.get_prompt("text_summarization",{"topic": "MCP transportation"})
        print(f"[HARSH]======>>>>>.Prompt: {prompt.messages}")
        
        
    print(f"\nAfter context exit, connected: {client.is_connected()}")
    
    
if __name__ == "__main__":
    asyncio.run(main())    
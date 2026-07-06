from __future__ import annotations

import asyncio

from fastmcp import Client


MSP_URL = "http://127.0.0.1:8765/mcp"


async def main() -> None:
    print("=" * 60)
    print("OPTION 4: HTTP transport (MSP server)")
    print("=" * 60)

    client = Client(MSP_URL)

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
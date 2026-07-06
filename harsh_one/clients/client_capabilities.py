import asyncio
import json
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_basics.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("OPTION 5: Server capability introspection")
    print("=" * 60)

    client = Client(SERVER)

    async with client:
        section("Connection state")
        print(f"is_connected: {client.is_connected()}")
        
        section("Tools (list_tools)")
        for tool in await client.list_tools():
            print(f"  name:        {tool.name}")
            print(f"  description: {tool.description}")
            if tool.inputSchema:
                print(f"  inputSchema: {json.dumps(tool.inputSchema, indent=4)[:200]}…")
            print()

        section("Resources (list_resources)")
        for res in await client.list_resources():
            print(f"  uri:         {res.uri}")
            print(f"  name:        {res.name}")
            print(f"  description: {res.description}")
            print()

        section("Resource templates (list_resource_templates)")
        templates = await client.list_resource_templates()
        for tmpl in templates:
            print(f"  uriTemplate: {tmpl.uriTemplate}")
            print(f"  name:        {tmpl.name}")
            print()

        section("Prompts (list_prompts)")
        for prompt in await client.list_prompts():
            print(f"  name:        {prompt.name}")
            print(f"  description: {prompt.description}")
            print()

        section("Transport probe (via server_transport.py)")
        transport_client = Client(HERE.parent / "servers" / "server_transprt.py")
        async with transport_client:
            report = await transport_client.call_tool("get_transportinfo", {})
            print(report.data)


if __name__ == "__main__":
    asyncio.run(main())

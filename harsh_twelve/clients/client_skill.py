from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_skill.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)
    
    
    
async def main() -> None:
    print("=" * 60)
    print("S12: Skills — procedural knowledge as MCP resources")
    print("=" * 60)
    
    async with Client(SERVER) as client:
        section("Discovered skill:// URIs")
        resources = await client.list_resources()
        for resource in resources:
            print(f"  {resource.uri}")

        section("Read SKILL.md — agent instructions")
        skill = await client.read_resource("skill://greeting_skill/SKILL.md")
        print(skill[0].text)

        section("Read _manifest — file index")
        manifest = await client.read_resource("skill://greeting_skill/_manifest")
        print(manifest[0].text)

        section("Read supporting file — examples.txt")
        examples = await client.read_resource("skill://greeting_skill/examples.txt")
        print(examples[0].text)

    print("""
  Key concepts:
    Skills are RESOURCES, not tools — clients read them into context
    skill://<name>/SKILL.md     → primary instructions
    skill://<name>/_manifest    → directory listing metadata
    add_provider(SkillsDirectoryProvider(roots=...)) scans on startup
        """)


if __name__ == "__main__":
    asyncio.run(main())
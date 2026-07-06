from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_argument.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)
    
    
async def main() -> None:
    print("=" * 60)
    print("S5 DEEP DIVE: Prompt Arguments")
    print("=" * 60)

    client = Client(SERVER)
    
    async with client:
        section("Step 1 — Inspect argument schemas")
        for p in await client.list_prompts():
            print(f"  {p.name}: {p.description}")
            if p.arguments:
                print(f"    arguments: {p.arguments}")  
                for arg in p.arguments:
                    rquired = "required" if arg.required else "optional"
                    print(f"      {arg.name} ({rquired}): {arg.description}")
                    
        section("Step 2 — Required + optional args (build_search_query)")
        result = await client.get_prompt(
            "build_search_query",
            {"query": "shoe", "limit": 5},
        )     
        print(result.messages[0].content.text)
        
        
        section("Step 3 — Boolean flag changes rendered text (code_review)") 
        strict = await client.get_prompt(
            "code_review",
            {"language": "Python", "focus": "security", "strictness": True},
        )
        print(f"\n  strict=True:\n{strict.messages[0].content.text}")
        relaxed = await client.get_prompt(
            "code_review",
            {"language": "Python", "focus": "security", "strictness": False},
        )
        print(f"\n  strict=False:\n{relaxed.messages[0].content.text}")
              
              
              
if __name__ == "__main__":
    asyncio.run(main())
from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_basic.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)
    
    
    
def show_messages(result) -> None:   
    print(f"  message count: {len(result.messages)}")
    for i, message in enumerate(result.messages, 1):
        print(f"  {i}. {message}")
        
        
async def main() -> None:
    print("=" * 60)
    print("S3 DEEP DIVE: Basic tools — discovery & invocation")
    print("=" * 60)

    client = Client(SERVER)

    async with client:
        section("Step 1 — Discover prompts (list_prompts)")
        prompts = await client.list_prompts()
        for prompt in prompts:
            print(f"  {prompt.name}: {prompt.description}")
            if prompt.arguments:
                print(f"    arguments: {prompt.arguments}")  
                for arg in prompt.arguments:
                    rquired = "required" if arg.required else "optional"
                    print(f"      {arg.name} ({rquired}): {arg.description}")
                    
        section("Step 2 — Render sync prompt (explain_topic)")
        result = await client.get_prompt("explain_topic", {"topic": "MCP prompts"})
        show_messages(result)

        section("Step 3 — Render async prompt with default (write_greeting)")
        result = await client.get_prompt(
            "write_greeting",
            {"name": "Sam", "tone": "casual"},
        )
        show_messages(result)            
        section("Mental model")
        print("""
  call_tool()    → server runs YOUR code, returns result
  read_resource()→ server returns DATA
  get_prompt()   → server returns MESSAGE TEMPLATES for an LLM
        """)            
                
                
                
if __name__ == "__main__":
    asyncio.run(main())                 
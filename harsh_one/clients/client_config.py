from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVERS = HERE.parent / "servers"

config = {
    "mcpServers": {
        "math": {
            "command": "python",
            "args": [str(SERVERS / "server_math.py")],
        },
        "text": {
            "command": "python",
            "args": [str(SERVERS / "server_text.py")],
        },
    }
}


async def main() -> None:
    print("=" * 60)
    print("OPTION 3: MCP config — multiple stdio servers")
    print("=" * 60)

    client = Client(config)
    
    
    async with client:
        
        tools = await client.list_tools()
        print("[tools available]")
        for tool in tools:
            print(f"  {tool}")
            
            
        sum_result = await client.call_tool("math_add", {"a": 5, "b": 7})
        print(f"[HARSH]======>>>>>.  Sum result: {sum_result}")    
        
        greet = await client.call_tool("text_greet", {"text": "hello world"})
        print(f"[HARSH]======>>>>>.  Greet result: {greet}")
        
        
        
if __name__ == "__main__":
    asyncio.run(main())
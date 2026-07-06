from __future__ import annotations

import asyncio
import json
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "server" / "server_outputschema.py"


async def main() -> None:
    print("=" * 60)
    print("S3 DEEP DIVE: Output Schema introspection")
    print("=" * 60)

    client = Client(SERVER)

    async with client:
        for tool in await client.list_tools():
            print(f"\n{'─' * 50}")
            print(f"Tool: {tool.name}")
            print(f"Return annotation drives this schema:")
            print(json.dumps(tool.outputSchema, indent=2))

        # print(f"\n{'─' * 50}")
        # print("Quick call to verify schema matches runtime data")
        # result = await client.call_tool("get_user_model", {})
        # print(f"  get_user_model().data = {result.data}")


if __name__ == "__main__":
    asyncio.run(main())

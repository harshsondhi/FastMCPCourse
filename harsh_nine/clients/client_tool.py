import asyncio
import os
from dotenv import load_dotenv
from pathlib import Path

from fastmcp import Client
from fastmcp.client.sampling.handlers.anthropic import AnthropicSamplingHandler
from mcp.types import SamplingCapability, SamplingToolsCapability

load_dotenv()

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_tool.py"

async def main():
    client = Client(
        str(SERVER),
        sampling_handler=AnthropicSamplingHandler(
            default_model="claude-sonnet-4-6",
        ),
        sampling_capabilities=SamplingCapability(tools=SamplingToolsCapability()),
    )

    async with client:
        result = await client.call_tool(
            "build_quote",
            {"sku": "SKU-100", "destination_country": "Spain"},
        )
        print("Client received:\n", result.data)


if __name__ == "__main__":
    asyncio.run(main())

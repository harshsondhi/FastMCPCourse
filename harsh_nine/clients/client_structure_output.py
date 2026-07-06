import asyncio
from dotenv import load_dotenv

import mcp.types
from fastmcp import Client
from pathlib import Path
from fastmcp.client.sampling.handlers.anthropic import AnthropicSamplingHandler

load_dotenv()

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_structured_output.py"

async def main():
    client = Client(
        SERVER,
        sampling_handler=AnthropicSamplingHandler(
            default_model="claude-sonnet-4-5",
        ),
        sampling_capabilities=mcp.types.SamplingCapability(
            tools=mcp.types.SamplingToolsCapability()
        ),
    )

    async with client:
        result = await client.call_tool(
            "summarize_topic",
            {"topic": "FastMCP structured output"},
        )

        print("Client received structured data:")
        print(result.data)


if __name__ == "__main__":
    asyncio.run(main())

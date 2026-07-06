import asyncio
from dotenv import load_dotenv
from pathlib import Path

from fastmcp import Client
from fastmcp.client.sampling.handlers.anthropic import AnthropicSamplingHandler

load_dotenv()

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_multiturn.py"
async def main():
    client = Client(
        str(SERVER),
        sampling_handler=AnthropicSamplingHandler(
            default_model="claude-sonnet-4-5",
        ),
    )

    async with client:
        result = await client.call_tool(
            "answer_with_context",
            {"question": "How should I structure my FastMCP server?"},
        )

        print("Client received:")
        print(result.data)


if __name__ == "__main__":
    asyncio.run(main())

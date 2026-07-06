import asyncio
import os
from pathlib import Path
from dotenv import load_dotenv
from fastmcp import Client
from fastmcp.client.sampling import SamplingMessage, SamplingParams, RequestContext
from anthropic import AsyncAnthropic

load_dotenv()

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_sampling.py"

anthropic = AsyncAnthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))


async def sampling_handler(
    messages: list[SamplingMessage],
    params: SamplingParams,
    context: RequestContext,
) -> str:
    anthropic_messages = [
        {"role": msg.role, "content": getattr(msg.content, "text", str(msg.content))}
        for msg in messages
    ]

    print(f"anthropic messages: {anthropic_messages}")

    response = await anthropic.messages.create(
        model="claude-haiku-4-5-20251001",
        messages=anthropic_messages,
        max_tokens=params.maxTokens or 512,
    )

    return "".join(
        block.text
        for block in response.content
        if getattr(block, "type", None) == "text"
    )


async def main() -> None:
    client = Client(SERVER, sampling_handler=sampling_handler)
    async with client:
        result = await client.call_tool("sample_context", {})
        print("Client received:\n", result.data)


if __name__ == "__main__":
    asyncio.run(main())

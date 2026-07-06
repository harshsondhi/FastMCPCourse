import asyncio
import random
from dotenv import load_dotenv
from pathlib import Path


from fastmcp import Client
from fastmcp.client.sampling.handlers.anthropic import AnthropicSamplingHandler
from fastmcp.client.sampling.handlers.openai import OpenAISamplingHandler


load_dotenv()


def choose_handler():
    choices = [
        (
            "Anthropic",
            AnthropicSamplingHandler(
                default_model="claude-sonnet-4-20250514",
            ),
        ),
        (
            "OpenAI",
            OpenAISamplingHandler(
                default_model="gpt-4o",
            ),
        ),
    ]
    return random.choice(choices)


async  def main() -> None:
    name, handler = choose_handler()
    print(f"Using {name} sampling handler")

    HERE = Path(__file__).resolve().parent
    SERVER = HERE.parent / "servers" / "server_sampling.py"

    client = Client(SERVER, sampling_handler=handler)

    async with client:
        result = await client.call_tool("sample_context", {})
        print("Client received:\n", result.data)

if __name__ == "__main__":
    asyncio.run(main())
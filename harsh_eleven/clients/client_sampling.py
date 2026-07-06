"""
Client 04 — Sampling handler + server tools (agentic loop)

The client LLM (Anthropic or OpenAI) requests server tools during ctx.sample.
The SERVER executes those tools and feeds results back until the LLM finishes.

Requires ANTHROPIC_API_KEY or OPENAI_API_KEY in fastmcp-course/.env

Run:
  uv run python clients/client_04_sampling_handler.py
  uv run python clients/client_04_sampling_handler.py --provider openai
"""

from __future__ import annotations

import argparse
import asyncio
import os
from pathlib import Path

import mcp.types
from dotenv import load_dotenv
from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_sampling.py"

load_dotenv()

ANTHROPIC_MODEL = "claude-sonnet-4-20250514"
OPENAI_MODEL = "gpt-4o-mini"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


def build_handler(provider: str | None):
    if provider == "openai":
        if not os.environ.get("OPENAI_API_KEY"):
            raise RuntimeError("OPENAI_API_KEY not set in fastmcp-course/.env")
        from fastmcp.client.sampling.handlers.openai import OpenAISamplingHandler

        return OpenAISamplingHandler(default_model=OPENAI_MODEL), f"openai/{OPENAI_MODEL}"

    if provider == "anthropic" or os.environ.get("ANTHROPIC_API_KEY"):
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise RuntimeError("ANTHROPIC_API_KEY not set in fastmcp-course/.env")
        from fastmcp.client.sampling.handlers.anthropic import AnthropicSamplingHandler

        return AnthropicSamplingHandler(default_model=ANTHROPIC_MODEL), f"anthropic/{ANTHROPIC_MODEL}"

    if os.environ.get("OPENAI_API_KEY"):
        from fastmcp.client.sampling.handlers.openai import OpenAISamplingHandler

        return OpenAISamplingHandler(default_model=OPENAI_MODEL), f"openai/{OPENAI_MODEL}"

    raise RuntimeError(
        "No API key found. Set ANTHROPIC_API_KEY or OPENAI_API_KEY in fastmcp-course/.env"
    )


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--provider",
        choices=["anthropic", "openai", "auto"],
        default="auto",
        help="LLM provider (default: auto — Anthropic if both keys set)",
    )
    args, _ = parser.parse_known_args()

    provider = None if args.provider == "auto" else args.provider
    handler, mode = build_handler(provider)

    print("=" * 60)
    print("S11: Sampling + Server Tools — client LLM drives tool loop")
    print("=" * 60)
    print(f"Mode: {mode}")
    print("Watch STDERR: [SAMPLING-TOOL] = server runs tool after LLM requests it\n")

    client = Client(
        SERVER,
        sampling_handler=handler,
        sampling_capabilities=mcp.types.SamplingCapability(
            tools=mcp.types.SamplingToolsCapability()
        ),
    )

    async with client:
        section("Direct MCP call — list_glossary (outside sampling loop)")
        glossary = await client.call_tool("list_glossary", {})
        print(f"  {glossary.data}")

        section("rewrite_text — ctx.sample + tools → agentic loop")
        result = await client.call_tool(
            "rewrite_text",
            {"text": "This FastMCP sampling feature is incomplete and may break."},
        )
        print(f"  ToolResult: {result.data}")
        print(f"  history_length={result.data['history_length']} (expect >2 when tools ran)")

        section("sampling_map")
        mapping = await client.call_tool("sampling_map", {})
        for key, value in mapping.data.items():
            print(f"  {key}: {value}")

        print("""
  Key concepts:
    ctx.sample(tools=[...])       — offer SamplingTools to the client LLM
    Anthropic/OpenAI handler      — LLM returns tool_use OR final text
    Server runs SamplingTool      — [SAMPLING-TOOL] in STDERR
    SamplingResult.history        — grows: user → tool_use → tool results → answer
        """)


if __name__ == "__main__":
    asyncio.run(main())

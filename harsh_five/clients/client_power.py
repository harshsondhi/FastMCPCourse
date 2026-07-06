from __future__ import annotations

import asyncio
import json
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_power.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S5 DEEP DIVE: Power Patterns")
    print("=" * 60)

    client = Client(SERVER)

    async with client:
        section("Step 1 — Tool composes resource + prompt (build_product_blurb)")
        result = await client.call_tool("build_product_blurb", {})
        print(result.data)

        section("Step 2 — Prompts exposed as tools (PromptsAsTools)")
        tools = await client.list_tools()
        prompt_tools = [t.name for t in tools if t.name in ("list_prompts", "get_prompt", "summarize", "classify_intent")]
        print(f"  Relevant tools: {prompt_tools}")

        section("Step 3 — Call get_prompt TOOL (not client.get_prompt)")
        tool_result = await client.call_tool(
            "get_prompt",
            {
                "name": "summarize",
                "arguments": {
                    "text": "MCP prompts let servers ship reusable LLM conversation starters.",
                },
            },
        )
        parsed = json.loads(tool_result.data)
        print(f"  Rendered: {parsed['messages'][0]['content']}")

        section("Step 4 — PromptResult via tool bridge vs direct get_prompt")
        direct = await client.get_prompt(
            "classify_intent",
            {"message": "Your app keeps crashing on login"},
        )
        tool_result = await client.call_tool(
            "get_prompt",
            {
                "name": "classify_intent",
                "arguments": {"message": "Your app keeps crashing on login"},
            },
        )
        parsed = json.loads(tool_result.data)
        print(f"  direct get_prompt meta: {direct.meta}")
        print(f"  tool bridge meta:       {parsed.get('meta')}  (may be stripped)")
        print(f"  messages via tool: {len(parsed['messages'])}")


if __name__ == "__main__":
    asyncio.run(main())

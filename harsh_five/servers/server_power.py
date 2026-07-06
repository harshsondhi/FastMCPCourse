from __future__ import annotations

import json
import sys

from fastmcp import Context, FastMCP
from fastmcp.dependencies import CurrentContext
from fastmcp.prompts import Message, PromptResult
from fastmcp.server.transforms import PromptsAsTools

mcp = FastMCP(name="harsh-prompts-power")


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


@mcp.resource("app://profile")
def app_profile() -> str:
    """Return a JSON string representing the app's profile."""
    return json.dumps(
        {
            "name": "Nova Analytics",
            "version": "2.4.1",
            "audience": "data engineers",
        }
    )
    
    
@mcp.prompt
def describe_product(name:str, version: str, audience: str) -> str:
    """Return a short description of the product."""
    return (
        f"Write a 2-paragraph product description.\n"
        f"Product: {name} v{version}\n"
        f"Target audience: {audience}\n"
        "Tone: professional, benefit-focused."
    )
    
    
    
@mcp.tool
async def build_product_blurb(ctx: Context = CurrentContext()) -> str:    
    """Read profile resource, render describe_product, return both for inspection."""
    resource_result = await ctx.read_resource("app://profile")
    profile = json.loads(resource_result.contents[0].content)
    prompt_result: PromptResult = await ctx.get_prompt(
        "describe_product",
        {
            "name": profile["name"],
            "version": profile["version"],
            "audience": profile["audience"],
        },
    )
    rendered = prompt_result.messages[0].content.text
    return (
        "PROFILE DATA:\n"
        f"{json.dumps(profile, indent=2)}\n\n"
        "RENDERED PROMPT (feed this to your LLM):\n"
        f"{rendered}"
    )
    
    
@mcp.prompt
def summarize(text: str) -> str:
    log("summarize prompt rendered")
    return f"Summarize the following text in 3 bullet points:\n\n{text}"


@mcp.prompt
def classify_intent(message: str) -> PromptResult:
    log("classify_intent prompt rendered")
    return PromptResult(
        messages=[
            Message(
                "Classify the user message into: question, complaint, feature_request, other.\n"
                "Reply with JSON: {\"intent\": \"...\", \"confidence\": 0.0-1.0}"
            ),
            Message(f"Message to classify:\n{message}", role="user"),
        ],
        meta={"task": "intent-classification"},
    )


mcp.add_transform(PromptsAsTools(mcp))


if __name__ == "__main__":
    mcp.run()    
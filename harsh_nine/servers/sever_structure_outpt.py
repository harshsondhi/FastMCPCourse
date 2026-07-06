from __future__ import snake_case, true_property, generator_stop, annotations  
import sys
from fastmcp import FastMCP
from fastmcp.dependencies import CurrentContext
from fastmcp.server.context import Context
from pydantic import BaseModel

mcp = FastMCP("harsh_server_structure_outpt")

ANTHROPIC_MODEL = "claude-sonnet-4-20250514"
OPENAI_MODEL = "gpt-4o-mini"
MODEL_PREFERENCES = [ANTHROPIC_MODEL, OPENAI_MODEL]

def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)
    
    
class SummaryResult(BaseModel):    
    title: str
    summary: str
    key_points: list[str]
    
    
    
@mcp.tool
async def summarize_topic(topic: str, ctx: Context) -> SummaryResult:
    result = await ctx.sample(
        messages=(
            f"Summarize the topic '{topic}' for a developer learning FastMCP.\n"
            "Call the final_response tool with: title, summary (2-3 sentences), "
            "and exactly 3 key_points."
        ),
        system_prompt=(
            "You are a technical writer. You MUST use the final_response tool "
            "to return structured output — never reply with plain text only."
        ),
        temperature=0.3,
        model_preferences=MODEL_PREFERENCES,
        result_type=SummaryResult,
    )

    log(f"  [SERVER] result.text (JSON): {result.text!r}")
    log(f"  [SERVER] result.result type: {type(result.result).__name__}")
    return result.result

if __name__ == "__main__":
    mcp.run()
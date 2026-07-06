import sys
from fastmcp import FastMCP
from fastmcp.dependencies import CurrentContext
from fastmcp.server.context import Context
from mcp.types import SamplingMessage, TextContent


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)
    
    
mcp = FastMCP("harsh_server_multiturn")

@mcp.tool
async def answer_with_context(question: str, ctx: Context = CurrentContext()) -> str:   
    
    messages =[
        SamplingMessage(
            role="user",
            content=TextContent(
                type="text",
                text="I am working on a Python project that uses FastMCP.",
            ),
        ),
        SamplingMessage(
            role="assistant",
            content=TextContent(
                type="text",
                text="Got it. What would you like to know about your project?",
            ),
        ),
        SamplingMessage(
            role="user",
            content=TextContent(
                type="text",
                text=question,
            ),
        ),
    ] 
    
    
    log("Sending multi-turn conversation to LLM:")
    for m in messages:
        log(f"{m.role}: {m.content.text}")

    result = await ctx.sample(messages=messages)

    log("Model reply:")
    log(result.text or "")

    return result.text or ""


if __name__ == "__main__":
    mcp.run()

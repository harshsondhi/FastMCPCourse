import sys
from fastmcp import FastMCP
from fastmcp.dependencies import CurrentContext
from fastmcp.server.context import Context
from mcp.types import ModelPreferences, ModelHint

def log(msg:str):
    print(msg, file=sys.stderr, flush=True)
    
    
mcp = FastMCP("harsh_server_parameters")

@mcp.tool
async def sample_context(ctx: Context = CurrentContext()) -> str:
    reply = await ctx.sample(
                             messages="Write a short poem about the current context in JSON format.",
                             system_prompt="You are a helpful assistant that returns JSON only.",
                             model_preferences=["claude-haiku-4-5-20251001"],
                             temperature=0.5,
                             max_tokens=200,
                             mask_error_details=True
            )
    
    
    log(f"Text: {reply.text}")
    log(f"Result: {reply.result}")
    log(f"History: {reply.history}")

    return reply.text or ""


if __name__ == "__main__":
    mcp.run()
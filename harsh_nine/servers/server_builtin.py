import json
import re
import sys
from fastmcp import FastMCP
from fastmcp.dependencies import CurrentContext
from fastmcp.server.context import Context

def log(msg:str):
    print(msg, file=sys.stderr, flush=True)
    
    
mcp = FastMCP("harsh_server_sampling")


@mcp.tool
async def sample_context(ctx: complex = CurrentContext()) -> dict:
    """Return the current context as a dictionary."""
    log(f"  [HANDLER] sample_context()")
    alogprint = {
        "request_id": ctx.request_id,
        "session_id": ctx.session_id,
        "client_id": ctx.client_id,
        "task_id": ctx.task_id,
        "origin_request_id": ctx.origin_request_id,
        "is_background_task": ctx.is_background_task,
        "transport": ctx.transport,
    }
    print(f"  [HANDLER] sample_context() alog={alogprint}")
    
    reply = await ctx.sample("Write a short poem about the current context in JSON format.") 
    log(f"Result: {reply}\n")
    log(f"Text: {reply.text}\n")
    log(f"Result: {reply.result}\n")
    log(f"History {reply.history}\n")

    # Strip markdown code fences if the LLM wrapped the JSON
    raw = reply.text.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    return json.loads(raw)

if __name__ == "__main__":
    mcp.run()
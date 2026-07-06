from __future__ import annotations
import sys
import time

from fastmcp import FastMCP
from fastmcp.server.middleware import Middleware, MiddlewareContext


mcp = FastMCP("harsh_server_response")

def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)
    
    
class ResultAnnotator(Middleware):
    """Demonstrates how to modify the response before it is sent back to the client."""

    async def on_call_tool(self, context: MiddlewareContext, call_next):
        msg = context.message
        log(f"  [on_call_tool] tool={msg.name!r} args={dict(msg.arguments or {})}")
        result = await call_next(context)
        # structured_content is {"result": <int>} due to FastMCP's auto-wrapping schema.
        # We must keep "result" or the MCP client rejects the response.
        original = (result.structured_content or {}).get("result")
        result.structured_content = {
            "result": original,
            "timestamp": time.time(),
            "source": "ResultAnnotator middleware",
            "note": "This result was modified by the server middleware.",
        }
        return result
    
    
mcp.add_middleware(ResultAnnotator())

@mcp.tool
async def compute(x: int) -> int:
    log(f"  [HANDLER] compute(x={x})")
    return x * 2


if __name__ == "__main__":
    mcp.run()
    
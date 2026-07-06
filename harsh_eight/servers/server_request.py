from __future__ import annotations
import sys
from fastmcp import FastMCP
from fastmcp.server.middleware import Middleware, MiddlewareContext

mcp = FastMCP("harsh_request")

def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


class DefaultArgumentsInterjection(Middleware):
    async def on_call_tool(self, context: MiddlewareContext, call_next):
        msg = context.message
        if msg.name == "multiply":
            # Inject default arguments if not provided
            args = dict(msg.arguments or {})
            if "a" not in args:
                args["a"] = 1
            if "b" not in args:
                args["b"] = 2
            msg.arguments = args
            
        if msg.name == "search":
            # Inject default arguments if not provided
            args = dict(msg.arguments or {})
            if "limit" not in args:
                args["limit"] = 10
            msg.arguments = args    
             
        return await call_next(context)
    
    
mcp.add_middleware(DefaultArgumentsInterjection())


@mcp.tool
async def multiply(a: int, b: int) -> int:
    log(f"  [HANDLER] multiply(a={a}, b={b})")
    return a * b


@mcp.tool
async def search(query: str, limit: int) -> dict:
    log(f"  [HANDLER] search(query={query!r}, limit={limit})")
    return {"query": query, "limit": limit, "results": [f"hit-{i}" for i in range(min(limit, 3))]}


if __name__ == "__main__":
    mcp.run()    
from __future__ import annotations
import sys
from fastmcp import FastMCP

from fastmcp.server.middleware import Middleware, MiddlewareContext

mcp = FastMCP("harsh_server_custom")

def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


class HookDispatchDemo(Middleware):
    """Demonstrates how the three hook levels narrow from broad to specific."""

    async def on_message(self, context: MiddlewareContext, call_next):
        # context.method is always available; context.message.name is only on tool calls
        log(f"  [HOOK] on_message: method={context.method!r}")
        return await call_next(context)

    async def on_request(self, context: MiddlewareContext, call_next):
        log(f"  [HOOK] on_request: method={context.method!r}")
        return await call_next(context)

    async def on_call_tool(self, context: MiddlewareContext, call_next):
        log(f"  [HOOK] on_call_tool: tool={context.message.name!r}")
        return await call_next(context)


mcp.add_middleware(HookDispatchDemo())


@mcp.tool
async def greet(name: str) -> str:
    """Return a greeting for the given name."""
    return f"Hello, {name}!"


if __name__ == "__main__":
    mcp.run()

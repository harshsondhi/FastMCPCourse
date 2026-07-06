"""
S8 Deep Dive — Operation Hooks (per MCP method)
===============================================

HIDDEN CONCEPT: Every MCP method has a dedicated middleware hook.

  initialize        → on_initialize
  tools/list        → on_list_tools
  tools/call        → on_call_tool
  resources/list    → on_list_resources
  resources/read    → on_read_resource
  prompts/list      → on_list_prompts
  prompts/get       → on_get_prompt

ALTERNATIVE: implement __call__ on Middleware for a single raw enter/exit
wrapper around ALL methods (see RawHandlerDemo — commented out below).

Run:
    uv run python servers/server_operation_hooks.py
"""

from __future__ import annotations

import sys

from fastmcp import FastMCP
from fastmcp.server.middleware import Middleware, MiddlewareContext

mcp = FastMCP(name="harsh-s8-operation-hooks")


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


class OperationHookDemo(Middleware):
    async def on_initialize(self, context: MiddlewareContext, call_next):
        log("  [on_initialize]")
        await call_next(context)

    async def on_list_tools(self, context: MiddlewareContext, call_next):
        log("  [on_list_tools]")
        return await call_next(context)

    async def on_call_tool(self, context: MiddlewareContext, call_next):
        msg = context.message
        log(f"  [on_call_tool] name={msg.name!r} args={dict(msg.arguments or {})}")
        return await call_next(context)

    async def on_list_resources(self, context: MiddlewareContext, call_next):
        log("  [on_list_resources]")
        return await call_next(context)

    async def on_read_resource(self, context: MiddlewareContext, call_next):
        log(f"  [on_read_resource] uri={context.message.uri!r}")
        return await call_next(context)

    async def on_list_prompts(self, context: MiddlewareContext, call_next):
        log("  [on_list_prompts]")
        return await call_next(context)

    async def on_get_prompt(self, context: MiddlewareContext, call_next):
        msg = context.message
        log(f"  [on_get_prompt] name={msg.name!r}")
        return await call_next(context)


class RawHandlerDemo(Middleware):
    """Single __call__ hook — raw enter/exit for every method."""

    async def __call__(self, context: MiddlewareContext, call_next):
        log(f"  [raw enter] {context.method}")
        result = await call_next(context)
        log(f"  [raw exit]  {context.method}")
        return result


mcp.add_middleware(OperationHookDemo())
# mcp.add_middleware(RawHandlerDemo())  # uncomment to see raw wrapper


@mcp.tool
async def add(a: int, b: int) -> int:
    return a + b


@mcp.resource("demo://data")
async def demo_resource() -> str:
    return "resource content"


@mcp.prompt(name="demo_prompt")
def demo_prompt() -> str:
    return "demo prompt"


if __name__ == "__main__":
    mcp.run()

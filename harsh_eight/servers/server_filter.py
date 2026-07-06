from __future__ import annotations
import sys

from fastmcp import FastMCP
from fastmcp.server.middleware import Middleware, MiddlewareContext 
from fastmcp.exceptions import ToolError

mcp = FastMCP("harsh_server_filter")

def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)
    
    
class AdminToolFilter(Middleware):   
    def __init__(self, role: str):
        self.role = role
    
    async def on_call_tool(self, context: MiddlewareContext, call_next):
        msg = context.message
        log(f"  [on_call_tool] tool={msg.name!r} args={dict(msg.arguments or {})}")

        if self.role != "admin" and msg.name == "delete_user":
            raise ToolError("Access denied: You do not have permission to call this tool.")

        return await call_next(context)

    async def on_list_tools(self, context: MiddlewareContext, call_next):
        log(f"  [on_list_tools] role={self.role!r}")
        result = await call_next(context)

        if self.role != "admin":
            result = [tool for tool in result if tool.name != "delete_user"]

        return result
    
    
    
    
mcp.add_middleware(AdminToolFilter(role="user"))  # Change role to "admin" to allow access to delete_user

@mcp.tool(tags=["admin"])
async def delete_user() -> str:
    return "all data deleted"


@mcp.tool
async def status() -> str:
    return "ok"


if __name__ == "__main__":
    mcp.run()    

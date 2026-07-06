from fastmcp import FastMCP
from fastmcp.dependencies import CurrentContext
from fastmcp.server.context import Context


mcp = FastMCP(name="Transport Server")



@mcp.tool
async def get_transportinfo(ctx: Context = CurrentContext()) -> str:
    """Return the active transport and a transport-specific message."""
    transport = ctx.transport
    if transport == "stdio":
        return f"Active transport is stdio. This is a message from the stdio transport.server={ctx.fastmcp.name}"
    elif transport in ("sse", "streamable-http"):
        return f"Active transport is http. This is a message from the http transport.server={ctx.fastmcp.name}"
    else:
        return f"Active transport is {transport}. This is a message from an unknown transport.server={ctx.fastmcp.name}"




if __name__ == "__main__":
    mcp.run()
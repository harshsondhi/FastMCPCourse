from fastmcp import Context, FastMCP
from fastmcp.dependencies import CurrentContext


mcp = FastMCP("harsh_context_basics")



@mcp.tool
async def greet(name:str, ctx: Context = CurrentContext()) -> str:
    """Minimal Context usage: send a log message back to the client."""
    await ctx.info(f"Greeting requested for: {name}")
    return f"Hello, {name}!"




@mcp.tool
async def show_context_fields(ctx: Context=CurrentContext()) -> dict:
    """Return the fields Context exposes — your 'under the hood' map."""
    info: dict = {
        "server_name": ctx.fastmcp.name,
        "transport": ctx.transport,
        "request_id": ctx.request_id,
        "client_id": ctx.client_id,
    }
    
    try:
        info["session_id"] = ctx.session_id
    except RuntimeError:
        info["session_id"] = None  # session not established on first call

    if ctx.request_context and ctx.request_context.meta:
        meta = ctx.request_context.meta
        info["client_meta"] = {
            "user_id": getattr(meta, "user_id", None),
            "trace_id": getattr(meta, "trace_id", None),
        }
    else:
        info["client_meta"] = None

    return info


if __name__ == "__main__":
    mcp.run()
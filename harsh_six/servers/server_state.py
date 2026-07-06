from fastmcp import Context, FastMCP
from fastmcp.dependencies import CurrentContext


mcp = FastMCP("harsh_context_basics")


@mcp.tool
async def initiate_visist(ctx: Context = CurrentContext()) -> str:
    """Simulate a visit initiation, returning a unique visit ID."""
    visit_id = f"visit-{ctx.request_id}"
    await ctx.info(f"Initiated visit with ID: {visit_id}")
    await ctx.set_state("visit_id", visit_id)
    await ctx.set_state("visits", 1)
    return "Session started — state keys: visit_id, visits"


@mcp.tool
async def increment_visits(ctx: Context = CurrentContext()) -> str:
    """Increment the visit count in the session state."""
    visits = await ctx.get_state("visits")
    if visits is None:
        visits = 0
    visits += 1
    await ctx.set_state("visits", visits)
    await ctx.info(f"Visit count incremented to: {visits}")
    return f"Visit count is now: {visits}"  



@mcp.tool
async def end_visit(ctx: Context = CurrentContext()) -> str:
    """End the visit session and clear the state."""
    await ctx.info("Ending visit session.")
    await ctx.delete_state("visit_id")
    await ctx.delete_state("visits")
    return "Session ended — state cleared."



if __name__ == "__main__":
    mcp.run()
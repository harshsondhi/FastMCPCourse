
from __future__ import annotations

import sys
from dataclasses import dataclass

from fastmcp import FastMCP
from fastmcp.dependencies import CurrentContext
from fastmcp.server.context import Context

mcp = FastMCP(name="harsh-s11-elicitation")


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


@dataclass
class UserProfile:
    first_name: str
    last_name: str
    age: int
    
    
    
    
@mcp.tool
async def collect_profile(ctx: Context = CurrentContext()) -> dict:
    """Single structured elicitation — blocks until client responds."""
    log("  [SERVER] about to ctx.elicit(UserProfile)")
    result = await ctx.elicit(
        message="Please enter your profile information",
        response_type=UserProfile,
    )

    log(f"  [SERVER] elicit returned action={result.action!r}")
    if result.action == "accept" and result.data:
        user = result.data
        return {"status": "accepted", "first_name": user.first_name, "last_name": user.last_name, "age": user.age}
    if result.action == "decline":
        return {"status": "declined", "fallback": "anonymous-user"}
    return {"status": "cancelled"}    


@mcp.tool
async def plan_meeting(ctx: Context = CurrentContext()) -> str:
    """Multi-step elicitation inside one tool — two sequential prompts."""
    topic = await ctx.elicit("Meeting topic?", response_type=str)
    if topic.action != "accept" or not topic.data:
        return f"Stopped at topic: {topic.action}"

    duration = await ctx.elicit("Duration in minutes?", response_type=int)
    if duration.action != "accept" or duration.data is None:
        return f"Stopped at duration: {duration.action}"

    return f"Scheduled: {topic.data} for {duration.data} minutes"


@mcp.tool
async def confirm_only(ctx: Context = CurrentContext()) -> str:
    """response_type=None — accept/decline/cancel with no payload."""
    result = await ctx.elicit(
        message="Proceed with deployment?",
        response_type=None,
    )
    return f"User chose: {result.action}"


if __name__ == "__main__":
    mcp.run()

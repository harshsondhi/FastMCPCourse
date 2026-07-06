"""
S6 Deep Dive — Elicitation (server asks the user mid-tool)
==========================================================

Elicitation = the server pauses a tool and asks the CLIENT to collect
user input, then resumes the tool with the answer.

  result = await ctx.elicit("Question?", response_type=str)

The client must provide elicitation_handler=... to answer prompts.
Three outcomes:
  AcceptedElicitation(data=...)  — user provided input
  DeclinedElicitation()          — user skipped (Enter with no input)
  CancelledElicitation()         — user aborted the flow

Run:
    uv run python servers/server_elicitation.py
"""

from fastmcp import Context, FastMCP
from fastmcp.dependencies import CurrentContext
from fastmcp.server.elicitation import (
    AcceptedElicitation,
    CancelledElicitation,
    DeclinedElicitation,
)

mcp = FastMCP(name="harsh-s6-elicitation")


@mcp.tool
async def plan_meeting(ctx: Context = CurrentContext()) -> str:
    """Two-step elicitation: topic, then duration."""
    topic_result = await ctx.elicit(
        "What is the meeting about?",
        response_type=str,
    )

    match topic_result:
        case AcceptedElicitation(data=topic):
            pass
        case DeclinedElicitation():
            topic = "weekly sync"
            await ctx.info("No topic — using default 'weekly sync'")
        case CancelledElicitation():
            return "Meeting planning cancelled."

    duration_result = await ctx.elicit(
        f"How many minutes for '{topic}'?",
        response_type=int,
    )

    match duration_result:
        case AcceptedElicitation(data=minutes):
            pass
        case DeclinedElicitation():
            minutes = 30
            await ctx.info("No duration — defaulting to 30 minutes")
        case CancelledElicitation():
            return "Meeting planning cancelled."

    return f"Scheduled: '{topic}' for {minutes} minutes"


if __name__ == "__main__":
    mcp.run()

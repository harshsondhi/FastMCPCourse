from __future__ import annotations

from fastmcp import FastMCP
from fastmcp.contrib.mcp_mixin import MCPMixin, mcp_prompt

mcp = FastMCP(name="harsh-prompts-metadata")


@mcp.prompt(
    name="write_greeting",
    title="Write Greeting",
    description="Writes a short greeting message for any occasion.",
    tags={"example", "greeting", "writing"},
    meta={"version": "1.0", "author": "harsh_foyr"},
    version=1,
)
async def writing_greetings(name: str, tone: str) -> str:
    """Ask the model to write a greeting for a given name."""
    return f"Hello, {name}! How are you today?"


class MessagePrompts(MCPMixin):
    """Group related prompts on a class — useful for larger servers."""

    @mcp_prompt(
        name="write_farewell",
        description="Writes a short farewell message.",
        tags={"example", "farewell", "writing"},
        version=1,
    )
    def write_farewell(self, name: str, reason: str = "leaving the company") -> str:
        return f"Write a warm farewell for {name} who is {reason}."


messages = MessagePrompts()
messages.register_prompts(mcp)


if __name__ == "__main__":
    mcp.run()

from __future__ import annotations

from fastmcp import FastMCP
from fastmcp.prompts import Message, PromptResult

mcp = FastMCP(name="harsh-prompts-multiturn")


@mcp.prompt
def sql_assistant(dialect: str="postgres") -> list[Message]:
    """Few-shot SQL helper — model sees examples before the real question."""
    messages = [
        Message(role="user", content=f"You are a {dialect} expert. Return only SQL, no prose."),
        Message(role="assistant", content="Understood. I will return valid SQL only."),
        Message(role="user", content="List users who signed up in the last 7 days."),
        Message(role="assistant", content=""" 
                "Now answer the user's nex
                
                """),
        Message(role="user", content="Now answer the user's next question using the same style."),
        
    ]
    return messages


@mcp.prompt
def support_escalation(customer: str, ticket_id: str) -> PromptResult:
    """Multi-turn support escalation — model sees context and instructions."""
    messages = [
        Message(
                "You are a senior support agent. Be empathetic, precise, and "
                "always confirm next steps before closing.",
                role="user",
            ),
            Message(
                f"Draft an escalation summary for customer {customer}, ticket {ticket_id}.\n"
                "Include: issue summary, steps tried, recommended escalation path.",
                role="user",
            ),
    ]
    return PromptResult(
        messages=messages,
        description="Support escalation conversation",
        meta={
            "customer": customer,
            "ticket_id": ticket_id,
            "priority": "high",
        },
    )


if __name__ == "__main__":
    mcp.run()
from __future__ import annotations
from pathlib import Path
from fastmcp import FastMCP
from fastmcp.prompts import Prompt, Message, PromptResult


mcp = FastMCP(name="harshtest-returntype", instructions="Demonstrates return type introspection")


@mcp.prompt
def clarification_request(topic: str) -> str:
    """Ask the model to clarify its request for information."""
    return (
        f"Can you clarify what you mean by '{topic}'? "
        "Please include context, constraints, and an example."
    )
    
    
    
@mcp.prompt
def design_feedback(component: str) -> list[Message]:
    """Ask the model to provide feedback on a design component."""
    messages = [
        Message(role="assistant", content="You are a design expert."),
        Message(role="user", content=f"Please provide feedback on the following component: {component}"),
    ]
    return messages
    
    
    
@mcp.prompt
def incident_triage(severity: str, service:str) -> PromptResult:
    """Ask the model to triage an incident report."""
    return PromptResult(
        messages=[
            
            Message(role="assistant", content="You are an incident response expert."),
            Message(role="user", content=f"Please triage the following incident: Severity: {severity}, Service: {service}"),
        ],
        description=f"Incident triage for {service} with severity {severity}",
        meta={"incident_id": 12345, "severity": severity, "service": service},
    )
    
    
    
if __name__ == "__main__":
    mcp.run()    
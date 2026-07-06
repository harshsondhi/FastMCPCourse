from __future__ import annotations
from pathlib import Path
from fastmcp import FastMCP 



MCP = FastMCP(name="harshtest-basic", instructions="Demonstrates basic FastMCP usage")

@MCP.prompt
def explain_topic(topic: str) -> str:
    """Ask the model to explain a topic in plain language."""
    return f"Explain '{topic}' to a beginner in 3 short paragraphs."




@MCP.prompt
def write_greeting(name:str,tone:str ="friendly") -> str:
    """Template for generating a greeting in a given tone."""
    return f"Write a {tone} greeting for {name}. Keep it under 50 words."


if __name__ == "__main__":
    MCP.run()
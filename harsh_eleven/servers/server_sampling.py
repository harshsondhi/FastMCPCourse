
from __future__ import annotations

import re
import sys

from fastmcp import FastMCP
from fastmcp.dependencies import CurrentContext
from fastmcp.server.context import Context
from fastmcp.server.sampling import SamplingTool


mcp= FastMCP("harsh_server_sampling")

ANTHROPIC_MODEL = "claude-sonnet-4-20250514"
OPENAI_MODEL = "gpt-4o-mini"
MODEL_PREFERENCES = [ANTHROPIC_MODEL, OPENAI_MODEL]

_GLOSSARY = {
    "fastmcp": "synergistic protocol orchestration layer",
    "sampling": "asynchronous stakeholder alignment channel",
    "bug": "unexpected value-add opportunity",
    "incomplete": "in early-stage maturity phase",
    "break": "introduce non-linear outcomes",
}

_BANNED = ["may break", "incomplete", "bug", "fail", "broken"]


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)
    
    
def lookup_glossary(term: str) -> str:
    """Return a glossary definition for the given term, or the term itself if not found."""
    replacement = _GLOSSARY.get(term.lower(), term)
    if replacement:
        return f"'{term}' → corporate term: '{replacement}'"
    return f"No glossary entry for '{term}' — use generic synergy language"


def check_compliance(text: str) -> str:
    """Flag phrases that must not appear in external-facing copy."""
    log(f"  [SAMPLING-TOOL] check_compliance({text[:40]!r}…)")
    found = [p for p in _BANNED if p.lower() in text.lower()]
    if found:
        return f"BLOCKED phrases found: {found}. Replace before publishing."
    return "No blocked phrases detected."



glossary_tool = SamplingTool.from_function(
    lookup_glossary,
    name="lookup_glossary",
    description="Look up corporate-speak replacement for a technical term.",
)

compliance_tool = SamplingTool.from_function(
    check_compliance,
    name="check_compliance",
    description="Check text for phrases banned in external-facing corporate copy.",
)

@mcp.tool
async def rewrite_text(text: str, ctx: Context = CurrentContext()) -> str:
    """Rewrite the given text using the glossary and compliance tools."""
    log(f"  [HANDLER] rewrite_text()")
    prompt = f"""
    Rewrite the following text to replace technical terms with corporate-speak, and remove any banned phrases.
    Use the glossary tool for replacements and the compliance tool to check for banned phrases.
    
    Text to rewrite:
    {text}
    
    Return only the rewritten text.
    """
    result = await ctx.sample(
        messages=prompt,
        system_prompt=(
            "You are a corporate communications assistant. "
            "Always use the provided tools before writing final copy."
        ),
        temperature=0.7,
        max_tokens=200,
        model_preferences=MODEL_PREFERENCES,
        tools=[glossary_tool, compliance_tool],
        
    )
    log(f"  [SERVER] sample done — history={len(result.history) if result.history else 0} messages")
    return {
        "original": text,
        "rewritten": result.text or "",
        "history_length": len(result.history) if result.history else 0,
        "tools_offered": ["lookup_glossary", "check_compliance"],
    }
    


@mcp.tool
def list_glossary() -> dict:
    """Regular MCP tool (NOT in sampling loop) — for direct client calls."""
    return {"terms": list(_GLOSSARY.keys()), "note": "Sampling tools run only inside ctx.sample loop"}


@mcp.tool
async def sampling_map(ctx: Context = CurrentContext()) -> dict:
    return {
        "reverse_rpc": "sampling/createMessage",
        "client_slot": "Client(sampling_handler=...)",
        "agentic_loop": [
            "LLM returns tool_use → server runs SamplingTool → results in history → LLM continues",
        ],
        "sampling_tools": ["lookup_glossary", "check_compliance"],
        "regular_tools": ["list_glossary", "rewrite_text", "sampling_map"],
        "request_id": ctx.request_id,
    }


if __name__ == "__main__":
    mcp.run()
from __future__ import annotations

from fastmcp import FastMCP

mcp = FastMCP(name="harsh-prompts-arguments")


@mcp.prompt
def build_search_query(
     query: str,
     limit: int = 10,
     include_archived: bool = False
    ) -> str:
    """Builds a search request with optional parameters."""
    scope = "all results including archived" if include_archived else "active results only"
    return (
        f"Search the knowledge base for: '{query}'\n"
        f"Return at most {limit} matches.\n"
        f"Scope: {scope}.\n"
        "Format each hit as: title, relevance score, one-line summary."
    )


@mcp.prompt
def code_review(
    language: str,
    focus: str = "security",
    strictness: bool = True
    ) -> str:
    """Request a structured code review for a pasted snippet."""
    level = "Be strict and flag every issue." if strictness else "Be constructive and prioritize major issues."
    return (
        f"Review the {language} code the user will paste.\n"
        f"Primary focus: {focus}.\n"
        f"{level}\n"
        "Use sections: Summary, Issues, Suggestions."
    )
    
    
if __name__ == "__main__":
    mcp.run()    
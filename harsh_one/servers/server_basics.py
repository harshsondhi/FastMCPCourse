from __future__ import annotations

import argparse
import sys

from fastmcp import FastMCP
from mcp.types import Icon

mcp = FastMCP(
    name="harshtest-basics",
    instructions="Demo server for S2 deep dive — weather, docs, summarization",
    version="0.1.0",
    icons=[
        Icon(
            src="https://commons.wikimedia.org/wiki/Category:Weather_icons#/media/File:Crystal_Project_kweather.png"
        )
    ],
    website_url="https://gofastmcp.com",
)

@mcp.tool
async def weather_lookup(city: str) -> str:
    """Returns the current weather in the specified city."""
    return f"The current weather in {city} is cloudy with a chance of meatballs"

@mcp.tool
def server_info() -> dict:
    """Returns metadata about this server instance (useful for debugging)."""
    return {
        "name": mcp.name,
        "version": str(mcp.version) if mcp.version else None,
        "tool_count": "see list_tools() on the client",
    }
    
    
@mcp.resource("resource://docs")
def docs_resource() -> str:
    """Returns documentation for this server."""
    return ("""
            This harshtest server exposes:
            • tools   — weather_lookup, server_info
            • resources — resource://docs
            • prompts — text_summarization
            """)
    
@mcp.resource("resource://cities/{city}")
def city_fact(city: str) -> str:
    """Template resource — URI parameters map to function arguments."""
    return f"{city} is a great place to visit."    

@mcp.prompt
async def text_summarization(topic: str) -> str:
    """Generic summarization template any MCP client can use."""
    return f"Write a three-sentence summary about: {topic}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--http",
        action="store_true",
        help="Run on Streamable HTTP instead of stdio",
    )
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    if args.http:
        print(f"Starting HTTP server on http://127.0.0.1:{args.port}/mcp", file=sys.stderr)
        mcp.run(transport="http", host="127.0.0.1", port=args.port)
    else:
        mcp.run()  # stdio — Client spawns this script as a subprocess


if __name__ == "__main__":
    main()
"""Text subprocess server — used by client_03_mcp_config.py (multi-server config)."""

import sys

from fastmcp import FastMCP


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


mcp = FastMCP("Text Server")


@mcp.tool
def greet(text: str) -> str:
    """Uppercase the input text."""
    log(f"greet called with {text}")
    return text.upper()


if __name__ == "__main__":
    mcp.run()

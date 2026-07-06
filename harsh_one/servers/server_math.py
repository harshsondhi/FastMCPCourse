"""Math subprocess server — used by client_03_mcp_config.py (multi-server config)."""

import sys

from fastmcp import FastMCP


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


mcp = FastMCP("Math Server")


@mcp.tool
def add(a: int, b: int) -> int:
    """Add two integers."""
    log(f"add called with {a} and {b}")
    return a + b


if __name__ == "__main__":
    mcp.run()

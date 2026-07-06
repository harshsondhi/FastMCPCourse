"""
S4 Deep Dive — Resource Error Handling
======================================

Mirrors fastmcp-course/s4/server_resource_error.py.

Two error paths when read_resource() fails:

  1. ResourceError  — intentional, user-facing (like ToolError for tools)
                      raise ResourceError("Item not found")
  2. Python Exception — unexpected; FastMCP wraps it for the client

Best practice: raise ResourceError for expected failures (404, bad input,
permission denied). Let unexpected bugs propagate as standard exceptions.

Run:
    uv run python servers/server_resource_error.py
"""

from __future__ import annotations

from fastmcp import FastMCP
from fastmcp.exceptions import ResourceError

mcp = FastMCP(name="harshtest-resource-errors")


@mcp.resource("demo://python-error")
def python_error() -> str:
    """Unhandled ValueError — client sees a generic resource read failure."""
    raise ValueError("Something went wrong internally")


@mcp.resource("demo://resource-error")
def controlled_error() -> str:
    """ResourceError — clean message intended for the client."""
    raise ResourceError("Requested item was not found")


@mcp.resource("files://{filename}")
def read_file(filename: str) -> str:
    """Business-logic ResourceError when file doesn't exist."""
    allowed = {"readme.txt", "config.json"}
    if filename not in allowed:
        raise ResourceError(f"File '{filename}' not found or not accessible")
    return f"Contents of {filename}"


@mcp.resource("demo://ok")
def ok_resource() -> str:
    """Happy path for comparison."""
    return "Resource read succeeded"


if __name__ == "__main__":
    mcp.run()



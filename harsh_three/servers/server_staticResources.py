from __future__ import annotations
from pathlib import Path

from fastmcp import FastMCP
from fastmcp.resources import (
    BinaryResource,
    DirectoryResource,
    FileResource,
    TextResource,
)

mcp = FastMCP(name="harshtest-static-resources", instructions="Demonstrates static resource registration")

HERE = Path(__file__).resolve().parent.parent
ASSETS = HERE / "assets"
DATA = HERE / "data"

mcp.add_resource(TextResource(
    uri="resource://hello",
    name="Hello Resource",
    description="A simple text resource",
    text="Hello from a TextResource — no handler function needed!",
    mime_type="text/plain",
    )
)

mcp.add_resource(BinaryResource(
    
    uri="resource://binary",
    name="Binary Resource",
    description="A simple binary resource",
    data=b"\x01\x02\x03\x04\x05",
    mime_type="application/octet-stream",
    )
)


mcp.add_resource(FileResource(
    uri="resource://file",
    name="File Resource",
    description="A simple file resource",
    path=ASSETS / "readme.txt",
    mime_type="text/plain",
    )
)

mcp.add_resource(DirectoryResource(
    uri="resource://data",
    name="Directory Resource",
    description="A simple directory resource",
    path=DATA,
    recursive=False,
    mime_type="application/json",
    )
)  

if __name__ == "__main__":
    mcp.run() 

from __future__ import annotations

import sys
from pathlib import Path

from fastmcp import FastMCP
from fastmcp.server.providers import FileSystemProvider


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


HERE = Path(__file__).resolve().parent
COMPONENTS = HERE.parent / "components"

log(f"  [FS] FileSystemProvider scanning {COMPONENTS}")
provider = FileSystemProvider(COMPONENTS)

mcp = FastMCP("hartsh-s12-filesystem", providers=[provider])


@mcp.tool
def server_identity() -> str:
    log("  [LOCAL] server_identity() — inline LocalProvider tool")
    return "filesystem_server"


if __name__ == "__main__":
    mcp.run()
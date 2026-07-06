from __future__ import annotations

import sys

from fastmcp import FastMCP

from server_sub import math

mcp = FastMCP("hartsh-s12-mounting")


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


log("  [MOUNT] attaching math sub-server with namespace='math'")
mcp.mount(math, namespace="math")


@mcp.tool
def echo(text: str) -> str:
    log("  [LOCAL] echo() — parent LocalProvider tool")
    return text


if __name__ == "__main__":
    mcp.run()

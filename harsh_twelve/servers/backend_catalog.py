from __future__ import annotations

import sys
from fastmcp import FastMCP

mcp = FastMCP("hartsh-catalog")

def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)
    
    
@mcp.tool
def search(query: str) -> str:
    log(f"  [CATALOG-HTTP] search(query={query!r}) — handler runs in THIS process")
    return f"catalog hits for '{query}': item-A, item-B"


@mcp.tool
def quote_of_the_day() -> str:
    log("  [CATALOG-HTTP] quote_of_the_day() — handler runs in THIS process")
    return "measure twice, cut once"


if __name__ == "__main__":
    log("  [CATALOG-HTTP] starting catalog server http://127.0.0.1:8101/mcp")
    mcp.run(transport="http", host="127.0.0.1", port=8101)
    
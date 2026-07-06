from __future__ import annotations

import sys
from fastmcp import FastMCP
from fastmcp.dependencies import CurrentContext, CurrentFastMCP, Depends
from fastmcp.server.context import Context

mcp = FastMCP("harsh_server_dependencies")


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)
    
    
def get_db() -> dict:
    log("  [DEP] get_db() — leaf dependency")
    return {"driver": "sqlite", "dsn": "memory://demo"}


def get_repo(db: dict = Depends(get_db)) -> dict:
    """Nested Depends: FastMCP resolves get_db first, then injects it here."""
    log("  [DEP] get_repo() — depends on get_db")
    return {"db": db, "table": "orders"}


def get_config() -> dict:
    log("  [DEP] get_config()")
    return {"environment": "development", "version": "1.0"}
    
    
@mcp.tool
async def describe_environment(
    query: str,
    ctx: Context = CurrentContext(),
    server: FastMCP = CurrentFastMCP(),
    config: dict = Depends(get_config),
    repo: dict = Depends(get_repo),
) -> dict:
    """Only `query` is in the public schema — everything else is injected."""
    await ctx.info(f"Handling query: {query}")
    log("  [HANDLER] describe_environment — all deps already resolved")

    return {
        "query": query,
        "request_id": ctx.request_id,
        "server_name": server.name,
        "config": config,
        "repo": repo,
    }
    
    

@mcp.tool
async def dependency_map(ctx: Context = CurrentContext()) -> dict:
    """Mental model of what FastMCP injects vs what the client sends."""
    return {
        "client_args": "only parameters WITHOUT Current*/Depends defaults",
        "CurrentContext": "per-request Context (logging, state, sample, ...)",
        "CurrentFastMCP": "server instance (name, tools, middleware)",
        "Depends(fn)": "call fn() each request; supports nested Depends",
        "this_request_id": ctx.request_id,
    }


if __name__ == "__main__":
    mcp.run()
    
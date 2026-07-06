
from __future__ import annotations
import json
import sys

from fastmcp import Context, FastMCP
from fastmcp.dependencies import CurrentContext 

mcp = FastMCP("harsh_server_access")


def log(msg: str) -> None:
    """Log to stderr with a prefix for clarity."""
    print(f"[SERVER] {msg}", file=sys.stderr, flush=True)
    
    
@mcp.resource("app://product") 
def product_facts() -> str:
    """Static product data — exposed as a resource URI."""
    log("product_facts() called")
    return json.dumps(
        {
            
            "name": "OrbitDB",
            "version": "3.1.0",
            "tagline": "synced edge storage for agents",
            
        }
    )
    
@mcp.prompt
def write_release_notes(name: str, version: str, tagline: str) -> str:
    """Template — returns text for an LLM, does NOT call an LLM."""
    return (
        f"Write release notes for {name} v{version}.\n"
        f"One-liner: {tagline}\n"
        "Format: ## Highlights, ## Breaking Changes, ## Upgrade path"
    )
    
    
@mcp.tool
async def generate_release_notes(ctx: Context = CurrentContext()) -> str:
    """Read product resource, render prompt, return both for inspection."""
    resource_result = await ctx.read_resource("app://product")
    product = json.loads(resource_result.contents[0].content)
    prompt_text = await ctx.get_prompt(
        "write_release_notes",
        {
            "name": product["name"],
            "version": product["version"],
            "tagline": product["tagline"],
        },
    )
    return (
        "PRODUCT DATA:\n"
        f"{json.dumps(product, indent=2)}\n\n"
        "RENDERED PROMPT (feed this to your LLM):\n"
        f"{prompt_text.messages[0].content.text}"
    )   
    
    
    
if __name__ == "__main__":
    mcp.run()          
   
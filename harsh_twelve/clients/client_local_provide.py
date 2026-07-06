from __future__ import annotations
import sys
from pathlib import Path
from fastmcp import FastMCP
import asyncio
from fastmcp import Client


HERE = Path(__file__).resolve().parent
SERVERS = HERE.parent / "servers"
SERVER_ALPHA = SERVERS / "server_alpha.py"
SERVER_BETA = SERVERS / "server_beta.py"
SERVER_GAMMA = SERVERS / "server_gama.py"

def section(title: str) -> None:
    """Helper function to print clean UI sections in the terminal."""
    print(f"\n{'─' * 60}")
    print(title)
    print("─" * 60)
    
    
async def call_server(server_path: Path, label: str ) -> None:
    """
    Spawns an MCP Server process dynamically, discovers its tool capabilities,
    and runs both shared and server-specific tools.
    """
    
    config = {
        "mcpServers": {
            "srv": {
                "command": sys.executable,  # Uses the current active python environment
                "args": [str(server_path)],
                "cwd": str(HERE),
            }
        }
    }
    
    
    async with Client(config) as client:
        # 1. Ask the server what tools it supports (Discovery Phase)
        tools = await client.list_tools()
        print(f" Detected Tools : {[t.name for t in tools]}")
        
        # 2. Call the core platform tools inherited by all servers
        identify = await client.call_tool("identify", {})
        version = await client.call_tool("platform_version", {})
        name = await client.call_tool("server_name", {})
        
        print(f"   └─ identify         → {identify.data}")
        print(f"   └─ platform_version → {version.data}")
        print(f"   └─ server_name      → {name.data}")

        # 3. Logically check if this server has its specific unique feature tool
        feature_tool = f"{label}_feature"
        if any(t.name == feature_tool for t in tools):
            feature = await client.call_tool(feature_tool, {})
            print(f"   └─ {feature_tool:<16} → {feature.data}")
            
            
            
            
async def main() -> None:
    print("=" * 60)
    print("MCP CLIENT RUNNER: Scaled with Shared LocalProvider Framework")
    print("=" * 60)
    print("Active Targets:")
    print("  - server_alpha.py (Shared + Alpha tools)")
    print("  - server_beta.py  (Shared + Beta tools)")
    print("  - server_gamma.py (Shared + Gamma tools)")
    
    # Execute lifecycle check against all three target environments
    section("Alpha Server Execution Block")
    await call_server(SERVER_ALPHA, "alpha")

    section("Beta Server Execution Block")
    await call_server(SERVER_BETA, "beta")

    section("Gamma Server Execution Block")
    await call_server(SERVER_GAMMA, "gamma")
    
    print(f"\n{'=' * 60}\nExecution Cycle Completed Successfully.\n{'=' * 60}")

if __name__ == "__main__":
    asyncio.run(main())            
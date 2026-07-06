"""
Client — Proxy gateway under-the-hood tour (proxy_alt)

Spawns the HTTP catalog backend, connects to proxy_gateway.py, and walks
through local vs forwarded tool calls across two different proxy mounts.

Run:
  cd fastmcp-course/harsh_foyr/hartsh_twelve
  uv run python proxy_alt/client_proxy_alt.py
"""

from __future__ import annotations

import asyncio
import socket
import subprocess
import sys
import time
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVERS = HERE.parent / "servers"
CATALOG_BACKEND = SERVERS / "backend_catalog.py"
GATEWAY = SERVERS / "backend_gateway.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


def wait_for_port(host: str, port: int, timeout: float = 12.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.5)
            if sock.connect_ex((host, port)) == 0:
                return
        time.sleep(0.1)
    raise TimeoutError(f"port {host}:{port} not ready after {timeout}s")


async def main() -> None:
    print("=" * 60)
    print("S12 PROXY ALT — gateway merges HTTP + stdio backends")
    print("=" * 60)
    print("Architecture:")
    print("  client → proxy_gateway.py (stdio)")
    print("            ├─ [local]  gateway_status, routing_map")
    print("            ├─ [proxy]  catalog_*  → HTTP :8101")
    print("            └─ [proxy]  inventory_* → stdio subprocess")
    print("\nSpawning HTTP catalog backend on :8101 …\n")

    catalog_proc = subprocess.Popen(
        [sys.executable, str(CATALOG_BACKEND)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )

    try:
        wait_for_port("127.0.0.1", 8101)
        print("  HTTP catalog ready\n")
        print("Watch STDERR for layer tags:")
        print("  [GATEWAY] [PROXY-CATALOG] [CATALOG-HTTP]")
        print("  [PROXY-INVENTORY] [INVENTORY-STDIO]\n")

        async with Client(GATEWAY) as client:
            section("1. Merged tool catalog (one flat list)")
            tools = await client.list_tools()
            for tool in sorted(tools, key=lambda t: t.name):
                origin = "LOCAL"
                if tool.name.startswith("catalog_"):
                    origin = "PROXY→HTTP"
                elif tool.name.startswith("inventory_"):
                    origin = "PROXY→stdio"
                print(f"  {tool.name:30} [{origin}]")

            section("2. Local gateway tool — never forwarded")
            status = await client.call_tool("gateway_status", {})
            print(f"  gateway_status → {status.data}")

            section("3. HTTP proxy — catalog_search")
            print("  Flow: client → gateway → hidden Client → :8101/mcp → search()")
            search = await client.call_tool("catalog_search", {"query": "widgets"})
            print(f"  catalog_search → {search.data}")

            section("4. HTTP proxy — catalog_quote_of_the_day")
            quote = await client.call_tool("catalog_quote_of_the_day", {})
            print(f"  catalog_quote_of_the_day → {quote.data}")

            section("5. Stdio proxy — inventory_stock_level")
            print("  Flow: client → gateway → spawns backend_inventory.py → stock_level()")
            stock = await client.call_tool("inventory_stock_level", {"sku": "SKU-9"})
            print(f"  inventory_stock_level → {stock.data}")

            section("6. Stdio proxy — inventory_warehouse_ping")
            ping = await client.call_tool("inventory_warehouse_ping", {})
            print(f"  inventory_warehouse_ping → {ping.data}")

            section("7. Routing map — which backend owns what")
            routing = await client.call_tool("routing_map", {})
            for key, value in routing.data.items():
                print(f"  {key}: {value}")

    finally:
        catalog_proc.terminate()
        try:
            catalog_proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            catalog_proc.kill()

    print("""
  Under-the-hood mental model:
    create_proxy(url)       → gateway holds a Client to remote HTTP MCP
    create_proxy("./x.py")  → gateway spawns x.py via stdio on demand
    mount(proxy, namespace) → prefixes tool names (catalog_, inventory_)

  Why namespace matters:
    Both backends could expose `ping` — prefixes keep names unique.

  What the outer client NEVER sees:
    Separate servers, ports, or subprocesses — only the gateway endpoint.

  Feature forwarding (not shown here, but automatic):
    Backend ctx.sample / ctx.info / progress → forwarded through proxy
        """)


if __name__ == "__main__":
    asyncio.run(main())

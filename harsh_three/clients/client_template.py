"""
Client 03 — Resource Templates
==============================

WHAT HAPPENS UNDER THE HOOD
---------------------------
  list_resource_templates()  → URIs with {placeholders} — not yet concrete
  read_resource(concrete_uri) → server matches template, extracts params

URI construction examples:
  users://alice/summary              → user_id="alice"
  logs://auth/2024/01/error.log      → service="auth", log_path="2024/01/error.log"
  greet://bob?language=fr            → name="bob", language="fr"

Run:
    uv run python clients/client_03_resource_templates.py
"""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_template.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def read_json(client: Client, uri: str) -> None:
    blocks = await client.read_resource(uri)
    data = json.loads(blocks[0].text)
    print(f"  URI: {uri}")
    print(f"  → {json.dumps(data, indent=4)}")


async def main() -> None:
    print("=" * 60)
    print("S4 DEEP DIVE: Resource Templates")
    print("=" * 60)

    client = Client(SERVER)

    async with client:
        section("Templates vs fixed resources")
        print("  Fixed resources:", [r.uri for r in await client.list_resources()])
        print("  Templates:")
        for tmpl in await client.list_resource_templates():
            print(f"    uriTemplate={tmpl.uriTemplate}")
            print(f"    name={tmpl.name}")

        section("Path parameter — users://{user_id}/summary")
        await read_json(client, "users://alice/summary")
        await read_json(client, "users://admin/summary")

        section("Wildcard — logs://{service}/{log_path*}")
        await read_json(client, "logs://auth/error.log")
        await read_json(client, "logs://auth/2024/01/error.log")
        await read_json(client, "logs://payments/2024/01/15/transactions.log")

        section("Query parameter — greet://{name}{?language}")
        for uri in ["greet://alice", "greet://alice?language=es", "greet://bob?language=fr"]:
            blocks = await client.read_resource(uri)
            print(f"  {uri} → {blocks[0].text!r}")

        section("Multiple path params — weather://{city}/{unit}")
        await read_json(client, "weather://london/c")
        await read_json(client, "weather://nyc/f")


if __name__ == "__main__":
    asyncio.run(main())

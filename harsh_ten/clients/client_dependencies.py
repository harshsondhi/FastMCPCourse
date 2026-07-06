import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_dependencies.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


async def main() -> None:
    print("=" * 60)
    print("S10: Dependency Injection — FastMCP fills params for you")
    print("=" * 60)
    print("Watch STDERR: [DEP] shows resolution order (leaf → parent)\n")

    client = Client(SERVER)

    async with client:
        section("Only `query` is sent — deps are injected on the server")
        result = await client.call_tool(
            "describe_environment",
            {"query": "Where am I running?"},
        )
        print(f"  Result: {result.data}")

        section("dependency_map — what is public vs injected")
        mapping = await client.call_tool("dependency_map", {})
        for key, value in mapping.data.items():
            print(f"  {key}: {value}")

        print("""
  Key concepts:
    CurrentContext()   — request-scoped; new Context every call
    CurrentFastMCP()   — server singleton (same object every call)
    Depends(fn)        — call fn() per request; may nest Depends
    Nested Depends     — DAG: get_db → get_repo (see STDERR order)
    inputSchema        — injected params are HIDDEN from the client/LLM
        """)


if __name__ == "__main__":
    asyncio.run(main())
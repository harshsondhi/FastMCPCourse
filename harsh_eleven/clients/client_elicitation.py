"""
Client 03 — Elicitation handler (server asks user mid-tool-call)

Run:
  uv run python clients/client_03_elicitation_handler.py
  uv run python clients/client_03_elicitation_handler.py --auto   # non-interactive
"""

from __future__ import annotations

import argparse
import asyncio
from dataclasses import dataclass
from pathlib import Path

from fastmcp import Client
from fastmcp.client.elicitation import ElicitResult, ElicitRequestParams, RequestContext

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_elicitation.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)


@dataclass
class UserProfile:
    first_name: str
    last_name: str
    age: int


def wrap_elicit_content(response_type: type | None, value):
    """Scalar str/int types must use response_type(value=...); dataclasses pass through."""
    if response_type is None:
        return None
    if isinstance(value, response_type):
        return value
    fields = getattr(response_type, "__dataclass_fields__", {})
    if "value" in fields:
        return response_type(value=value)
    return value


def make_elicitation_handler(auto: bool):
    """Factory so --auto can use canned answers for run_tour / CI."""

    canned = iter(
        [
            ("profile", UserProfile(first_name="Ada", last_name="Lovelace", age=36)),
            ("topic", "sprint planning"),
            ("duration", 45),
            ("confirm", None),
        ]
    )

    async def elicitation_handler(
        message: str,
        response_type: type | None,
        params: ElicitRequestParams,
        context: RequestContext,
    ) -> ElicitResult:
        print(f"\n  [ELICIT] message={message!r}")
        print(f"  [ELICIT] response_type={response_type}")
        print(f"  [ELICIT] schema={params.requestedSchema}")
        print(f"  [ELICIT] request_id={context.request_id}")

        if auto:
            tag, value = next(canned, ("decline", None))
            print(f"  [ELICIT auto] tag={tag} value={value!r}")
            if value is None and response_type is None:
                return ElicitResult(action="accept")
            if value is None:
                return ElicitResult(action="decline")
            return ElicitResult(action="accept", content=wrap_elicit_content(response_type, value))

        # Interactive mode
        if response_type is None:
            raw = input("  Accept? [y/N/c=cancel]: ").strip().lower()
            if raw == "c":
                return ElicitResult(action="cancel")
            if raw in ("y", "yes"):
                return ElicitResult(action="accept")
            return ElicitResult(action="decline")

        if hasattr(response_type, "__dataclass_fields__"):
            values = {}
            for field in response_type.__dataclass_fields__:
                raw = input(f"  {field}: ").strip()
                if raw == "":
                    return ElicitResult(action="decline")
                if raw.lower() == "cancel":
                    return ElicitResult(action="cancel")
                values[field] = int(raw) if field == "age" else raw
            return ElicitResult(action="accept", content=response_type(**values))

        raw = input("  > ").strip()
        if raw.lower() == "cancel":
            return ElicitResult(action="cancel")
        if raw == "":
            return ElicitResult(action="decline")
        parsed: object = int(raw) if response_type is int else raw
        return ElicitResult(action="accept", content=wrap_elicit_content(response_type, parsed))

    return elicitation_handler


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--auto", action="store_true", help="Canned answers (for run_tour)")
    args, _ = parser.parse_known_args()

    print("=" * 60)
    print("S11: Elicitation Handler — server pauses, client collects input")
    print("=" * 60)
    print(f"Mode: {'auto (canned)' if args.auto else 'interactive'}\n")

    client = Client(SERVER, elicitation_handler=make_elicitation_handler(args.auto))

    async with client:
        section("collect_profile — structured dataclass")
        profile = await client.call_tool("collect_profile", {})
        print(f"  ToolResult: {profile.data}")

        section("plan_meeting — two sequential elicit calls")
        meeting = await client.call_tool("plan_meeting", {})
        print(f"  ToolResult: {meeting.data}")

        section("confirm_only — response_type=None")
        confirm = await client.call_tool("confirm_only", {})
        print(f"  ToolResult: {confirm.data}")

        print("""
  Key concepts:
    ctx.elicit(...)              — reverse RPC; server blocks mid-tool
    Client(elicitation_handler=...) — required for elicit to work
    ElicitResult(action=...)     — accept | decline | cancel
    content=                     — handler return field; server reads result.data
    Scalar types (str/int)       — return response_type(value=...) not raw strings
    Multi-step                   — one tool can elicit many times sequentially
        """)


if __name__ == "__main__":
    asyncio.run(main())

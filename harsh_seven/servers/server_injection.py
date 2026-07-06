from __future__ import annotations

import time
from typing import Any

from fastmcp import FastMCP
from fastmcp.server.middleware.tool_injection import ToolInjectionMiddleware
from fastmcp.tools import Tool

# ── Platform module (imagine this lives in `corp_platform/ops.py`) ───────────

_SERVER_START = time.time()
_REQUEST_COUNT = 0



def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "billing-api"}


def readiness_check() -> dict[str, Any]:
    """Readiness ≠ liveness — checks dependencies, not just process up."""
    return {
        "ready": True,
        "uptime_sec": round(time.time() - _SERVER_START, 1),
        "dependencies": {"database": "ok", "queue": "ok"},
    }


def metrics_snapshot() -> dict[str, int]:
    return {"requests_processed": _REQUEST_COUNT, "injected_tools": 3}


PLATFORM_TOOLS = [
    Tool.from_function(fn=health_check, name="health_check"),
    Tool.from_function(fn=readiness_check, name="readiness_check"),
    Tool.from_function(fn=metrics_snapshot, name="metrics_snapshot"),
]

# ── App server ────────────────────────────────────────────────────────────────

mcp = FastMCP("harsh_server_injection")
mcp.add_middleware(ToolInjectionMiddleware(tools=PLATFORM_TOOLS))


@mcp.tool
async def process_invoice(invoice_id: str, amount: float) -> dict[str, Any]:
    """Business tool — increments the shared request counter."""
    global _REQUEST_COUNT
    _REQUEST_COUNT += 1
    return {"invoice_id": invoice_id, "amount": amount, "status": "processed"}


if __name__ == "__main__":
    mcp.run()
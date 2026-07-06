from __future__ import annotations

import json
import re
import sys
from typing import Any

from fastmcp import FastMCP
from fastmcp.server.middleware import Middleware, MiddlewareContext
from fastmcp.server.middleware.logging import LoggingMiddleware

mcp = FastMCP(name="harsh-s7-logging")

_SENSITIVE_KEYS = re.compile(r"(api_key|token|password|secret)", re.I)


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def _redact(obj: Any) -> Any:
    """Deep-redact dict keys that look sensitive."""
    if isinstance(obj, dict):
        return {
            k: "***REDACTED***" if _SENSITIVE_KEYS.search(k) else _redact(v)
            for k, v in obj.items()
        }
    if isinstance(obj, list):
        return [_redact(i) for i in obj]
    return obj


class RedactingLoggingMiddleware(LoggingMiddleware):
    """Log all requests and responses, but redact sensitive fields."""

    async def on_call_tool(self, context: MiddlewareContext, call_next):
        safe_args = _redact(dict(context.message.arguments or {}))
        log(f"  [REDACT-AUDIT] tool={context.message.name!r} safe_args={safe_args}")
        return await call_next(context)
    
    
    
    
mcp.add_middleware(RedactingLoggingMiddleware())
#mcp.add_middleware(LoggingMiddleware(include_payloads=True))    


@mcp.resource("config://service")
def service_config() -> str:
    """Resources are separate MCP operations — LoggingMiddleware logs reads too."""
    return json.dumps({"region": "us-east-1", "max_connections": 50})


@mcp.tool
async def provision_api_key(service_name: str, api_key: str) -> dict:
    """
    Handler never logs the key — but without redaction middleware,
    include_payloads=True would write it to stderr.
    """
    return {"service": service_name, "key_prefix": api_key[:4] + "****", "status": "active"}


@mcp.tool
async def search_audit_log(query: str, limit: int = 10) -> list[str]:
    return [f"event-{i}: matched '{query}'" for i in range(min(limit, 3))]


if __name__ == "__main__":
    mcp.run()
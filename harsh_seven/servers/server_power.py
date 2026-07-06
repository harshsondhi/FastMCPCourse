import asyncio
import sys
import time
import uuid
from typing import Any

from fastmcp import FastMCP
from fastmcp.server.middleware import Middleware, MiddlewareContext
from fastmcp.server.middleware.error_handling import ErrorHandlingMiddleware
from fastmcp.server.middleware.logging import LoggingMiddleware
from fastmcp.server.middleware.rate_limiting import RateLimitingMiddleware
from fastmcp.server.middleware.timing import TimingMiddleware
from fastmcp.server.middleware.tool_injection import ToolInjectionMiddleware
from fastmcp.tools import Tool


mcp = FastMCP(name="harsh-power")



_handler_calls: dict[str, int] = {"query_analytics": 0}
_QUERY_CACHE_SIM: dict[str, list[str]] = {}



class ToolCacheMiddleware(Middleware):
    """Simple TTL cache for specific tool calls.
    Workaround: ResponseCachingMiddleware in fastmcp 3.4.2 calls
    call_next(context=context) as a keyword arg, but _run_middleware's
    internal wrapped() names its parameter 'ctx', causing TypeError.
    """

    def __init__(self, ttl: float, included_tools: set[str]) -> None:
        self._ttl = ttl
        self._included = included_tools
        self._cache: dict[str, tuple[Any, float]] = {}

    def _cache_key(self, context: MiddlewareContext) -> str:
        msg = context.message
        return f"{msg.name}:{sorted((msg.arguments or {}).items())}"

    async def on_call_tool(self, context: MiddlewareContext, call_next):
        if context.message.name not in self._included:
            return await call_next(context)
        key = self._cache_key(context)
        if key in self._cache:
            result, expires = self._cache[key]
            if time.monotonic() < expires:
                print(f"  [CACHE] HIT {context.message.name!r}", file=sys.stderr, flush=True)
                return result
        result = await call_next(context)
        self._cache[key] = (result, time.monotonic() + self._ttl)
        print(f"  [CACHE] MISS {context.message.name!r} — stored for {self._ttl}s", file=sys.stderr, flush=True)
        return result


class TraceMiddleware(Middleware):
    """
    Custom distributed-tracing stub.

    HIDDEN DETAIL: context.message is available in every on_call_tool hook.
    Real systems attach trace_id to logs across all middleware layers.
    """

    async def on_call_tool(self, context: MiddlewareContext, call_next):
        trace_id = str(uuid.uuid4())[:8]
        tool = context.message.name
        args = dict(context.message.arguments or {})
        print(f"  [TRACE {trace_id}] → {tool} {args}", file=sys.stderr, flush=True)
        result = await call_next(context)
        print(f"  [TRACE {trace_id}] ← {tool}", file=sys.stderr, flush=True)
        return result
    
    
def ops_health() -> dict[str, Any]:
    return {
        "status": "ok",
        "handler_calls": dict(_handler_calls),
        "stack": [
            "RateLimiting",
            "Trace",
            "Timing",
            "ErrorHandling",
            "Logging",
            "ResponseCaching",
            "ToolInjection",
        ],
    }
    
    

# Outermost first
mcp.add_middleware(RateLimitingMiddleware(max_requests_per_second=8.0, burst_capacity=16))
mcp.add_middleware(TraceMiddleware())
mcp.add_middleware(TimingMiddleware())
mcp.add_middleware(ErrorHandlingMiddleware(transform_errors=True, include_traceback=False))
mcp.add_middleware(LoggingMiddleware(include_payloads=False))
mcp.add_middleware(ToolCacheMiddleware(ttl=5, included_tools={"query_analytics"}))
mcp.add_middleware(ToolInjectionMiddleware(tools=[Tool.from_function(fn=ops_health, name="ops_health")]))
    
    
    

@mcp.tool
async def query_analytics(metric: str, window_minutes: int = 60) -> dict[str, Any]:
    """
    Expensive read — cached by name+args. Handler counter proves HIT vs MISS.
    """
    _handler_calls["query_analytics"] += 1
    n = _handler_calls["query_analytics"]
    print(f"  [HANDLER] query_analytics({metric!r}) execution #{n}", file=sys.stderr, flush=True)
    await asyncio.sleep(0.9)

    if metric not in _QUERY_CACHE_SIM:
        _QUERY_CACHE_SIM[metric] = [f"{metric}-point-{i}" for i in range(3)]

    return {
        "metric": metric,
        "window_minutes": window_minutes,
        "data_points": _QUERY_CACHE_SIM[metric],
        "handler_execution": n,
        "queried_at": time.time(),
    }


@mcp.tool
async def run_report(job_type: str, records: int) -> float:
    """
    Uncached write-like operation — demonstrates error boundary.

    job_type='divide' with records=0 triggers ZeroDivisionError → middleware.
    """
    if job_type == "divide":
        return float(100 / records)  # records=0 → unhandled → ErrorHandlingMiddleware
    if job_type == "aggregate":
        await asyncio.sleep(0.2)
        return float(records * 1.5)
    raise ValueError(f"Unknown job_type: {job_type!r}")



if __name__ == "__main__":
    mcp.run()    
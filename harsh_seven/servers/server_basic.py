
from __future__ import annotations

import sys
import time
from typing import Any

from fastmcp import FastMCP
from fastmcp.exceptions import AuthorizationError
from fastmcp.server.middleware import Middleware, MiddlewareContext

mcp = FastMCP("harsh_server_middleware")


_SESSION = {"role": "viewer", "user": "alice@corp.com"}

def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


class RequestAuditMiddleware(Middleware):
   async def on_call_tool(self, context, call_next):
        msg = context.message
        log(
            f"  [AUDIT] method={context.method!r} "
            f"tool={msg.name!r} args={dict(msg.arguments or {})} "
            f"user={_SESSION['user']!r}"
        )
        return await call_next(context)
    
    
    
class AuthorizationMiddleware(Middleware):
    _RESTRICTED = {"delete_customer", "purge_audit_log"}
    
    async def on_call_tool(self, context: MiddlewareContext, call_next):
        tool = context.message.name
        if tool in self._RESTRICTED and _SESSION["role"] != "admin":
            log(f"  [AUTH] DENIED {tool!r} — role={_SESSION['role']!r} (short-circuit)")
            raise AuthorizationError(
                f"403 Forbidden: {tool!r} requires admin role (current: {_SESSION['role']!r})"
            )
        log(f"  [AUTH] allowed {tool!r}")
        return await call_next(context)
    
    
class ResponseEnvelopeMiddleware(Middleware):
    async def on_call_tool(self, context: MiddlewareContext, call_next):
        started = time.perf_counter()
        elapsed_ms = (time.perf_counter() - started) * 1000
        log(f"  [ENVELOPE] tool={context.message.name!r} took {elapsed_ms:.1f}ms")
        return await call_next(context)      
        
        
mcp.add_middleware(RequestAuditMiddleware())
mcp.add_middleware(AuthorizationMiddleware())
mcp.add_middleware(ResponseEnvelopeMiddleware())        



@mcp.tool
async def get_customer(customer_id: str) -> dict[str, Any]:
    """Read path — any role can call."""
    log(f"  [HANDLER] DB read for customer {customer_id!r}")
    return {"id": customer_id, "name": "Acme Corp", "tier": "enterprise"}


@mcp.tool
async def delete_customer(customer_id: str) -> str:
    """Destructive path — AuthorizationMiddleware blocks non-admin BEFORE this runs."""
    log(f"  [HANDLER] DB delete for customer {customer_id!r}")
    return f"Deleted customer {customer_id}"


@mcp.tool
async def elevate_session(role: str) -> str:
    """Simulates login upgrade — mutates _SESSION so next calls see new role."""
    _SESSION["role"] = role
    log(f"  [HANDLER] session role → {role!r}")
    return f"Session role is now {role!r}"


if __name__ == "__main__":
    mcp.run()

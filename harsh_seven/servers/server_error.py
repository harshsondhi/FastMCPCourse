from __future__ import annotations

from dataclasses import dataclass

from fastmcp import FastMCP
from fastmcp.server.middleware.error_handling import ErrorHandlingMiddleware

mcp = FastMCP("harsh_server_error")

mcp.add_middleware(
    ErrorHandlingMiddleware(transform_errors=True, include_traceback=False)
)

_BALANCES: dict[str, float] = {"acct-alice": 500.0, "acct-bob": 120.0}

@dataclass
class InsufficientFundsError(Exception):
    account_id: str
    balance: float
    attempted_withdrawal: float

    def __str__(self) -> str:
        return (
            f"Insufficient funds in {self.account_id}: "
            f"balance={self.balance}, attempted withdrawal={self.attempted_withdrawal}"
        )
        
        
def _do_transfer(from_account: str, to_account: str, amount: float) -> dict:
    available = _BALANCES.get(from_account, 0.0)
    if amount > available:
        raise InsufficientFundsError(from_account, amount, available)
    _BALANCES[from_account] -= amount
    _BALANCES[to_account] = _BALANCES.get(to_account, 0.0) + amount
    return {
        "from": from_account,
        "to": to_account,
        "amount": amount,
        "from_balance": _BALANCES[from_account],
    }
    
    
@mcp.tool
async def charge_card(account: str, amount: float) -> dict:
    """
    BUG PATH — unhandled exception bubbles to ErrorHandlingMiddleware.

    Simulates a programmer mistake: no validation before arithmetic.
    Client sees ToolError, not a Python traceback.
    """
    # Intentionally naive — will raise KeyError for unknown account
    remaining = _BALANCES[account] - amount
    _BALANCES[account] = remaining
    return {"account": account, "charged": amount, "remaining": remaining}


@mcp.tool
async def transfer_funds(from_account: str, to_account: str, amount: float) -> dict:
    """
    DOMAIN PATH — business exception ESCAPES to ErrorHandlingMiddleware.

    InsufficientFundsError is raised intentionally so you can compare with
    safe_transfer which catches the same error inside the tool.
    """
    return _do_transfer(from_account, to_account, amount)


@mcp.tool
async def safe_transfer(from_account: str, to_account: str, amount: float) -> dict:
    """
    EXPLICIT PATH — same domain rule, handled inside the tool.

    Compare with transfer_funds: identical business logic, but the tool
    owns the error message instead of middleware.
    """
    try:
        return _do_transfer(from_account, to_account, amount)
    except InsufficientFundsError as e:
        return {
            "ok": False,
            "error": "insufficient_funds",
            "account": e.account_id,
            "requested": e.attempted_withdrawal,
            "available": e.balance,
        }


if __name__ == "__main__":
    mcp.run()            
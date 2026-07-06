from __future__ import annotations

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

mcp = FastMCP(name="harshtest-errors")


@mcp.tool
async def divide(a:float, b:float) -> float:
    """Divide two numbers, raising an error if the divisor is zero."""
    if b == 0:
        raise ToolError("Division by zero is not allowed.")
    return a / b    


@mcp.tool
async def withdraw(account_id: int, amount: float) -> dict:
    """Withdraw funds. Demonstrates business-rule ToolErrors."""
    balances = {1: 100.0, 2: 50.0}
    if account_id not in balances:
        raise ToolError(f"Account {account_id} does not exist.")
    if amount <= 0:
        raise ToolError("Withdrawal amount must be positive.")
    if amount > balances[account_id]:
        raise ToolError(
            f"Insufficient funds: balance={balances[account_id]}, requested={amount}"
        )
    balances[account_id] -= amount
    return {"account_id": account_id, "withdrawn": amount, "balance": balances[account_id]}


@mcp.tool
async def risky_operation(should_fail: bool = False) -> str:
    """Demonstrates an unexpected (non-ToolError) exception."""
    if should_fail:
        raise RuntimeError("Simulated internal server failure")
    return "Operation succeeded"


if __name__ == "__main__":
    mcp.run()
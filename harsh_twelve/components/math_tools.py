from fastmcp.tools import tool


@tool
def add(a: int, b: int) -> str:
    return f"math tool result: a + b = {a + b}"

"""Supporting math sub-server for mounting demos."""

from fastmcp import FastMCP

math = FastMCP("Math Server")


@math.tool
def add(a: int, b: int) -> int:
    return a + b


@math.tool
def multiply(a: int, b: int) -> int:
    return a * b

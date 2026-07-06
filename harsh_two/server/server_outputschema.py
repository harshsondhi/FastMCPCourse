"""
S3 Deep Dive — Output Schema
============================

Mirrors fastmcp-course/s3/client_output_schema.py focus: how return type
annotations drive tool.outputSchema that clients see in list_tools().

FastMCP inspects the return annotation and generates a JSON Schema describing
what call_tool() will return. Clients use this to validate responses and
help LLMs parse structured results.

Run:
    uv run python servers/server_output_schema.py
"""

from __future__ import annotations

from dataclasses import dataclass
from typing_extensions import TypedDict

from fastmcp import FastMCP
from pydantic import BaseModel

mcp = FastMCP(name="harshtest-output-schema")


# --- Return type shapes that produce different output schemas ---


@mcp.tool
async def add(a: int, b: int) -> int:
    """Primitive int return → outputSchema type: integer."""
    return a + b


@mcp.tool
async def greet(name: str) -> str:
    """Primitive str return → outputSchema type: string."""
    return f"Hello, {name}!"


@mcp.tool
async def list_tagsList() -> list[str]:
    """list[str] return → outputSchema type: array of strings."""
    return ["python", "mcp", "fastmcp"]


class ProductDict(TypedDict):
    id: int
    name: str
    price: float


@mcp.tool
async def get_productDict() -> ProductDict:
    """TypedDict return → outputSchema with typed object properties."""
    return {"id": 1, "name": "Widget", "price": 9.99}


@dataclass
class User:
    id: int
    name: str


@mcp.tool
async def get_userDataClass() -> User:
    """dataclass return → outputSchema derived from dataclass fields."""
    return User(id=1, name="Alice")


class UserModel(BaseModel):
    id: int
    name: str
    email: str


@mcp.tool
async def get_user_model() -> UserModel:
    """Pydantic model return → outputSchema from model_json_schema()."""
    return UserModel(id=2, name="Bob", email="bob@example.com")


if __name__ == "__main__":
    mcp.run()

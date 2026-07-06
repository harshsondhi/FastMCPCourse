"""
S3 Deep Dive — Structured Output
================================

Mirrors fastmcp-course/s3/server_structured_output.py and shows how
structured return values appear on the client side.

Client result object:
  result.data              — parsed Python object (when schema is known)
  result.content           — raw MCP content blocks (TextContent, ImageContent, …)
  result.structured_content — JSON dict sent alongside content blocks

Run:
    uv run python servers/server_structured_output.py
"""

from __future__ import annotations

from dataclasses import dataclass
from typing_extensions import TypedDict

from fastmcp import FastMCP
from pydantic import BaseModel, Field

mcp = FastMCP(name="harshtest-structured-output")


@mcp.tool
async def add(a: int, b: int) -> int:
    """Simple primitive — data and structured_content both reflect the int."""
    return a + b


@dataclass
class User:
    id: int
    name: str
    role: str = "member"


class UserModel(BaseModel):
    id: int
    name: str
    email: str = Field(description="User email address")


@mcp.tool
async def get_user() -> User:
    """dataclass → serialized to JSON in structured_content."""
    return User(id=1, name="Alice", role="admin")


@mcp.tool
async def get_user_model() -> UserModel:
    """Pydantic BaseModel → full validation + rich schema."""
    return UserModel(id=2, name="Bob", email="bob@example.com")


class OrderSummary(TypedDict):
    order_id: int
    items: list[str]
    total: float


@mcp.tool
async def get_order_typedict() -> OrderSummary:
    """TypedDict → lightweight structured dict without a class."""
    return {
        "order_id": 42,
        "items": ["Shoes", "Socks"],
        "total": 98.50,
    }


@mcp.tool
async def list_users() -> list[UserModel]:
    """list[Model] → array of structured objects."""
    return [
        UserModel(id=1, name="Alice", email="alice@example.com"),
        UserModel(id=2, name="Bob", email="bob@example.com"),
    ]


if __name__ == "__main__":
    mcp.run()

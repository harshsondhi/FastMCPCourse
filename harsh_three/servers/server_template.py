from __future__ import annotations

import json

from fastmcp import FastMCP

mcp = FastMCP(name="harshtest-templates")


@mcp.resource("users://{user_id}/summary")
def get_user_summary(user_id: str) -> str:
    """Returns a JSON summary for any user_id."""
    return json.dumps(
        {
            "user_id": user_id,
            "display_name": f"User {user_id}",
            "account_status": "active",
            "plan": "free" if user_id != "admin" else "enterprise",
        },
        indent=2,
    )

@mcp.resource("logs://{service}/{log_path*}")
def get_user_details(service: str, log_path: str) -> str:
    """log_path captures everything after service/ (can include slashes)."""
    return json.dumps(
        {
            "service": service,
            "log_path": log_path,
            "message": f"Log data for {service}/{log_path}",
            "lines": 128,
        },
        indent=2,
    )


@mcp.resource("greet://{name}{?language}")
def greet(name: str, language: str ="en") -> str:
    """language comes from ?language=es in the URI query string."""
    greetings = {
        "en": f"Hello, {name}!",
        "es": f"Hola, {name}!",
        "fr": f"Bonjour, {name}!",
    }
    return greetings.get(language, greetings["en"])


@mcp.resource("weather://{city}/{unit}")
def city_weather(city: str, unit: str) -> str:
    """Two path segments → two function arguments."""
    temp = 22 if unit == "c" else 72
    symbol = "°C" if unit == "c" else "°F"
    return json.dumps({"city": city, "temperature": f"{temp}{symbol}", "conditions": "cloudy"})



if __name__ == "__main__":
    mcp.run()
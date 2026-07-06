from fastmcp.tools import tool


@tool
def health_check() -> str:
    return "health check ok"

from fastmcp import FastMCP

platform = FastMCP("shared_platform")

@platform.tool
def identify() -> str:
    """Returns basic environment identification info."""
    return "[PLATFORM] Core Shared Environment"


@platform.tool
def platform_version() -> str:
    """Returns the platform version."""
    return "1.0.0"

@platform.tool
def server_name() -> str:
    """Returns the server name."""
    return "[PLATFORM] Base Server Instance"

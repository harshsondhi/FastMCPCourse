from fastmcp import FastMCP
from shared_platform import platform

server = FastMCP("server_alpha", providers=[platform])


@server.tool
def alpha_feature() -> str:
    """Returns a string indicating that the alpha feature is active."""
    return "[ALPHA] Alpha feature is active!"


if __name__ == "__main__":
    server.run()
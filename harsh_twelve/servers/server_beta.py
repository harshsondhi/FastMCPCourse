from fastmcp import FastMCP
from shared_platform import platform

server = FastMCP("server_beta", providers=[platform])

@server.tool
def beta_feature() -> str:
    """Returns a string indicating that the beta feature is active."""
    return "[BETA] Beta feature is active!"


if __name__ == "__main__":
    server.run()
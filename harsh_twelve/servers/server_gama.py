from fastmcp import FastMCP

from shared_platform import platform

server = FastMCP("server_gama", providers=[platform])

@server.tool
def gama_feature() -> str:
    """Returns a string indicating that the gama feature is active."""
    return "[GAMA] Gama feature is active!"


if __name__ == "__main__":
    server.run()
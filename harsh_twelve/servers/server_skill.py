from __future__ import annotations

import sys
from pathlib import Path

from fastmcp import FastMCP
from fastmcp.server.providers.skills import SkillsDirectoryProvider

HERE = Path(__file__).resolve().parent
SKILLS_ROOT = HERE / "skills"


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


mcp = FastMCP("hartsh-skills")

log(f"  [SKILLS] SkillsDirectoryProvider roots={SKILLS_ROOT}")
mcp.add_provider(SkillsDirectoryProvider(roots=SKILLS_ROOT))


if __name__ == "__main__":
    mcp.run()

# FastMCP Course — Hands-on MCP Server & Client Development

A 12-module project-based course on building production-grade **Model Context Protocol (MCP)** servers and clients using [FastMCP](https://github.com/jlowin/fastmcp).

---

## What I Built

Each `harsh_*` module is a self-contained lesson with a working server and client pair, progressively covering more advanced MCP concepts.

| Module | Topic |
|--------|-------|
| `harsh_one` | MCP basics — stdio & HTTP transports, capabilities, memory |
| `harsh_two` | Tool decorators, argument validation, structured output, error handling |
| `harsh_three` | Static & dynamic resources, resource templates, error flows |
| `harsh_five` | Advanced tools — metadata, multi-turn, return types, power patterns |
| `harsh_six` | Context & state, access control, elicitation |
| `harsh_seven` | Middleware — logging/redaction, rate limiting, caching, dependency injection |
| `harsh_eight` | Custom middleware — request/response filtering, operation hooks |
| `harsh_nine` | LLM sampling — structured outputs, built-in tools, multi-turn with Anthropic |
| `harsh_ten` | Server lifecycle — lifespan hooks, background tasks, dependency management |
| `harsh_eleven` | Progress reporting, log handlers, elicitation, LLM sampling callbacks |
| `harsh_twelve` | Composition — mounting sub-servers, proxy gateways (HTTP + stdio), skills/resources |

---

## Key Concepts Covered

- **MCP Protocol** — tools, resources, prompts, sampling, elicitation
- **Transports** — stdio subprocess and HTTP/SSE
- **Middleware** — logging, auth, rate limiting, caching, custom hooks
- **Proxy & Composition** — `create_proxy()`, namespace mounting, gateway pattern
- **Skills** — `SkillsDirectoryProvider` for procedural knowledge as resources
- **LLM Sampling** — Anthropic & OpenAI callbacks inside MCP tool calls
- **Lifecycle** — lifespan context managers, background tasks, shared state

---

## Stack

- **Python 3.11+**
- **[FastMCP](https://github.com/jlowin/fastmcp)** with optional `anthropic`, `openai`, and `apps` extras
- **[uv](https://docs.astral.sh/uv/)** for dependency management

---

## Getting Started

```bash
# 1. Clone
git clone https://github.com/harshsondhi/FastMCPCourse.git
cd FastMCPCourse

# 2. Install dependencies
uv sync

# 3. Set up your API keys
cp .env.example .env
# edit .env and fill in your keys

# 4. Run any client
uv run python harsh_one/clients/client_stdio.py
uv run python harsh_twelve/clients/client_proxy.py
```

---

## Structure

```
FastMCPCourse/
├── harsh_one/          # Module 1
│   ├── clients/        # Client scripts (run these)
│   └── servers/        # MCP server implementations
├── harsh_two/ … harsh_twelve/
├── .env.example        # Required env vars (copy to .env)
├── pyproject.toml
└── uv.lock
```

---

## Course

Based on the **FastMCP** course on Udemy by Stefan — highly recommended for anyone building AI agent tooling.

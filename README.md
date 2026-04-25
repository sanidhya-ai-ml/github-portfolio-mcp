# github-portfolio-mcp

A **Model Context Protocol (MCP) server** that exposes your GitHub portfolio as AI-callable tools. Connect any MCP-compatible AI assistant (Claude, Cursor, Zed) and let it browse your repos, read READMEs, summarise projects with **Gemini 2.5 Flash**, inspect commits, and search your work — all from within a conversation.

No more copy-pasting GitHub links. The AI just calls the tools directly.

## How It Works

```
AI Client (Claude Desktop / Cursor / any MCP client)
              │
              │  MCP Protocol (SSE or stdio)
              ▼
     FastAPI Server  (port 8001)
     ├── GET  /sse         ← AI connects here (persistent stream)
     ├── POST /messages/   ← AI sends tool calls here
     └── GET  /health      ← health check

              │
              ▼
       mcp_server.py  (tool registry + handlers)
              │
     ┌────────┴────────┐
     ▼                 ▼
github_client.py   summariser.py
(GitHub REST API)  (Gemini 2.5 Flash)
```

## Tools Available

| Tool | Description |
|------|-------------|
| `list_repos` | List all repositories sorted by last updated |
| `get_repo_details` | Full metadata — stars, forks, language, topics, license |
| `get_readme` | Raw README content of any repository |
| `summarise_readme` | AI-generated 3-5 sentence summary using Gemini 2.5 Flash |
| `list_issues` | Open or closed issues (pull requests excluded) |
| `get_commits` | Recent commit history with messages and authors |
| `search_repos` | Keyword search scoped to a GitHub user |
| `get_user_profile` | Public GitHub profile — followers, repos, bio, location |

## Tech Stack

| Layer | Technology |
|-------|-----------|
| MCP Protocol | `mcp` Python SDK — SSE + stdio transports |
| HTTP Server | FastAPI 0.111 + Uvicorn |
| GitHub Data | httpx async client → GitHub REST API v3 |
| AI Summarisation | Gemini 2.5 Flash via OpenAI-compatible endpoint |
| Infrastructure | Docker (single container, non-root user) |

## Quick Start

### Prerequisites

- Docker Desktop ≥ 24
- Gemini API key — [get one free](https://aistudio.google.com/app/apikey)
- GitHub Personal Access Token (optional — increases rate limit from 60 to 5000 req/hr)

### Step 1 — Clone and configure

```bash
git clone https://github.com/sanidhya-ai-ml/github-portfolio-mcp.git
cd github-portfolio-mcp
cp .env.example .env
```

Edit `.env`:

```env
GEMINI_API_KEY=AIza...              # required
GITHUB_TOKEN=ghp_...               # optional but recommended
GITHUB_USERNAME=sanidhya-ai-ml     # default GitHub user for all tools
```

### Step 2 — Start the server

```bash
docker compose up --build -d
```

Server runs at **http://localhost:8001**

### Step 3 — Verify it's running

```bash
curl http://localhost:8001/health
# {"status": "ok", "service": "github-portfolio-mcp"}
```

### Step 4 — Connect your AI client

**Option A — Claude Desktop (stdio)**

Copy `claude_desktop_config.json` content into your Claude Desktop config:
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "github-portfolio": {
      "command": "python",
      "args": ["C:/path/to/github-portfolio-mcp/server/stdio_main.py"],
      "env": {
        "GEMINI_API_KEY": "your-key",
        "GITHUB_USERNAME": "sanidhya-ai-ml"
      }
    }
  }
}
```

**Option B — SSE (any MCP client)**

Point your MCP client to: `http://localhost:8001/sse`

## Testing the Tools

### Via curl (quick test)

```bash
# Health check
curl http://localhost:8001/health

# List repos (calls GitHub API directly)
# Use an MCP client or the SSE endpoint for tool calls
```

### Example AI Prompts

Once connected to Claude or any MCP client:

- *"List all of Sanidhya's GitHub repositories"*
- *"Summarise the README for job-tracker-agent"*
- *"What are the recent commits in github-portfolio-mcp?"*
- *"Search for repos related to RAG or LangChain"*
- *"Show me Sanidhya's GitHub profile stats"*
- *"What languages does Sanidhya use most across his repos?"*

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Returns `{"status": "ok"}` |
| `/sse` | GET | MCP SSE stream — AI clients connect here |
| `/messages/` | POST | MCP message handler — tool call dispatcher |

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GEMINI_API_KEY` | ✅ | — | Google AI Studio API key |
| `GITHUB_TOKEN` | optional | — | GitHub PAT — raises rate limit from 60 to 5000/hr |
| `GITHUB_USERNAME` | optional | `sanidhya-ai-ml` | Default user for all tool calls |

## How Gemini Summarisation Works

When you call `summarise_readme`:

```
GET /repos/{user}/{repo}/readme  (GitHub API)
        │
        ▼
  Base64 decode → raw markdown text
        │
        ▼
  Truncate to 8000 chars (token budget)
        │
        ▼
  Gemini 2.5 Flash
  System prompt: "3-5 sentence summary covering what it does,
                  tech stack, and key features"
        │
        ▼
  Clean plain-text summary returned to AI client
```

## GitHub Rate Limits

| Mode | Limit |
|------|-------|
| No token | 60 requests/hour |
| With `GITHUB_TOKEN` | 5,000 requests/hour |

Get a token at: https://github.com/settings/tokens
Required scopes: `read:user`, `public_repo`

## Two Transport Modes

### SSE (Server-Sent Events)
- Server runs as a persistent HTTP service
- AI client connects to `/sse` and sends calls to `/messages/`
- Best for: Docker deployments, team use, remote access
- Start with: `docker compose up -d`

### stdio
- Server runs as a child process spawned by the AI client
- Communication over stdin/stdout (no network needed)
- Best for: Claude Desktop, local development
- Start with: `python server/stdio_main.py`

## Project Structure

```
github-portfolio-mcp/
├── server/
│   ├── main.py            # FastAPI app + SSE MCP transport
│   ├── stdio_main.py      # stdio entry point for Claude Desktop
│   ├── mcp_server.py      # MCP Server — all 8 tool definitions & handlers
│   ├── github_client.py   # Async GitHub REST API v3 client
│   ├── summariser.py      # Gemini 2.5 Flash README summariser
│   └── requirements.txt
├── Dockerfile             # Multi-stage Python 3.12-slim, non-root user
├── docker-compose.yml
├── .env.example
├── claude_desktop_config.json
└── README.md
```

## Useful Commands

```bash
# Start server
docker compose up -d

# Rebuild after code changes
docker compose up --build -d

# View logs
docker compose logs -f mcp-server

# Stop
docker compose down
```

## Author

**Sanidhya Singh** — AI/ML Engineer
[GitHub](https://github.com/sanidhya-ai-ml) · [LinkedIn](https://www.linkedin.com/in/sanidhya-aiml)

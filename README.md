# github-portfolio-mcp

A **Model Context Protocol (MCP) server** that exposes your GitHub portfolio as AI-callable tools. Ask any MCP-compatible AI assistant to list your repos, summarise READMEs with Gemini, inspect commits, and search your projects — without leaving the chat.

## Tools

| Tool | Description |
|------|-------------|
| `list_repos` | List repositories sorted by last updated |
| `get_repo_details` | Full metadata for a specific repo |
| `get_readme` | Raw README content |
| `summarise_readme` | AI-generated 3-5 sentence summary (Gemini) |
| `list_issues` | Open/closed issues (PRs excluded) |
| `get_commits` | Recent commit history |
| `search_repos` | Keyword search scoped to a user |
| `get_user_profile` | Public GitHub profile info |

## Stack

- **MCP SDK** (`mcp` Python package) — SSE + stdio transports
- **FastAPI + Uvicorn** — HTTP server hosting `/sse` and `/messages/` endpoints
- **httpx** — Async GitHub REST API v3 client
- **Gemini 2.0 Flash** via OpenAI-compatible endpoint — README summarisation
- **Docker** — single-container deployment

## Quick Start

### Docker (recommended)

```bash
cp .env.example .env
# Fill in GEMINI_API_KEY and optionally GITHUB_TOKEN
docker compose up --build
```

Server runs at `http://localhost:8001`.

### Local

```bash
cd server
pip install -r requirements.txt
cp ../.env.example ../.env
# Edit .env with your keys
export $(cat ../.env | xargs)
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

## API Endpoints

| Endpoint | Purpose |
|----------|---------|
| `GET /health` | Health check |
| `GET /sse` | MCP SSE stream (clients connect here) |
| `POST /messages/` | MCP message handler |

## Claude Desktop Integration

Copy and adapt `claude_desktop_config.json` into your Claude Desktop config at:
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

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

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GEMINI_API_KEY` | Yes | — | Google AI Studio API key |
| `GITHUB_TOKEN` | No | — | GitHub PAT (increases rate limit 60→5000/hr) |
| `GITHUB_USERNAME` | No | `sanidhya-ai-ml` | Default GitHub user for all tools |

## Example Prompts

Once connected to Claude or any MCP client:

- *"List all of Sanidhya's GitHub repos"*
- *"Summarise the README for job-tracker-agent"*
- *"What are the recent commits in github-portfolio-mcp?"*
- *"Search for repos related to RAG or LangChain"*
- *"Show me Sanidhya's GitHub profile stats"*

## Project Structure

```
github-portfolio-mcp/
├── server/
│   ├── main.py            # FastAPI app + SSE MCP transport
│   ├── stdio_main.py      # stdio entry point for Claude Desktop
│   ├── mcp_server.py      # MCP Server, tool definitions & handlers
│   ├── github_client.py   # Async GitHub REST API client
│   ├── summariser.py      # Gemini README summariser
│   └── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── claude_desktop_config.json
└── README.md
```

## Author

**Sanidhya Singh** — AI/ML Engineer  
[GitHub](https://github.com/sanidhya-ai-ml) · [LinkedIn](https://www.linkedin.com/in/sanidhya-aiml)

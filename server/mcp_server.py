from __future__ import annotations

import json
import logging
import os
from typing import Any

from mcp.server import Server
from mcp.types import TextContent, Tool

import github_client as gh
from summariser import summarise_readme

logger = logging.getLogger(__name__)

DEFAULT_USER = os.environ.get("GITHUB_USERNAME", "sanidhya-ai-ml")

server = Server("github-portfolio-mcp")


def _json(obj: Any) -> list[TextContent]:
    return [TextContent(type="text", text=json.dumps(obj, indent=2, default=str))]


def _text(s: str) -> list[TextContent]:
    return [TextContent(type="text", text=s)]


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="list_repos",
            description="List GitHub repositories for a user, sorted by last updated.",
            inputSchema={
                "type": "object",
                "properties": {
                    "username": {
                        "type": "string",
                        "description": f"GitHub username (default: {DEFAULT_USER})",
                    },
                    "per_page": {
                        "type": "integer",
                        "description": "Number of repos to return (max 100, default 30)",
                        "default": 30,
                    },
                },
            },
        ),
        Tool(
            name="get_repo_details",
            description="Get detailed metadata for a specific GitHub repository.",
            inputSchema={
                "type": "object",
                "properties": {
                    "repo": {
                        "type": "string",
                        "description": "Repository name (e.g. 'job-tracker-agent')",
                    },
                    "username": {
                        "type": "string",
                        "description": f"GitHub username (default: {DEFAULT_USER})",
                    },
                },
                "required": ["repo"],
            },
        ),
        Tool(
            name="get_readme",
            description="Fetch the raw README content of a GitHub repository.",
            inputSchema={
                "type": "object",
                "properties": {
                    "repo": {"type": "string", "description": "Repository name"},
                    "username": {
                        "type": "string",
                        "description": f"GitHub username (default: {DEFAULT_USER})",
                    },
                },
                "required": ["repo"],
            },
        ),
        Tool(
            name="summarise_readme",
            description="Fetch the README of a repo and return an AI-generated 3-5 sentence summary using Gemini.",
            inputSchema={
                "type": "object",
                "properties": {
                    "repo": {"type": "string", "description": "Repository name"},
                    "username": {
                        "type": "string",
                        "description": f"GitHub username (default: {DEFAULT_USER})",
                    },
                },
                "required": ["repo"],
            },
        ),
        Tool(
            name="list_issues",
            description="List open or closed issues for a GitHub repository.",
            inputSchema={
                "type": "object",
                "properties": {
                    "repo": {"type": "string", "description": "Repository name"},
                    "username": {
                        "type": "string",
                        "description": f"GitHub username (default: {DEFAULT_USER})",
                    },
                    "state": {
                        "type": "string",
                        "enum": ["open", "closed", "all"],
                        "description": "Filter by issue state (default: open)",
                        "default": "open",
                    },
                    "per_page": {
                        "type": "integer",
                        "description": "Number of issues to return (default: 20)",
                        "default": 20,
                    },
                },
                "required": ["repo"],
            },
        ),
        Tool(
            name="get_commits",
            description="Get recent commit history for a GitHub repository.",
            inputSchema={
                "type": "object",
                "properties": {
                    "repo": {"type": "string", "description": "Repository name"},
                    "username": {
                        "type": "string",
                        "description": f"GitHub username (default: {DEFAULT_USER})",
                    },
                    "per_page": {
                        "type": "integer",
                        "description": "Number of commits to return (default: 10)",
                        "default": 10,
                    },
                },
                "required": ["repo"],
            },
        ),
        Tool(
            name="search_repos",
            description="Search repositories for a user by keyword (name, description, topic).",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query (e.g. 'fastapi', 'machine learning')",
                    },
                    "username": {
                        "type": "string",
                        "description": f"GitHub username to scope search (default: {DEFAULT_USER})",
                    },
                    "per_page": {
                        "type": "integer",
                        "description": "Number of results (default: 10)",
                        "default": 10,
                    },
                },
                "required": ["query"],
            },
        ),
        Tool(
            name="get_user_profile",
            description="Get public GitHub profile information for a user.",
            inputSchema={
                "type": "object",
                "properties": {
                    "username": {
                        "type": "string",
                        "description": f"GitHub username (default: {DEFAULT_USER})",
                    },
                },
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    username = arguments.get("username", DEFAULT_USER)

    if name == "list_repos":
        per_page = int(arguments.get("per_page", 30))
        result = await gh.list_repos(username=username, per_page=per_page)
        return _json(result)

    elif name == "get_repo_details":
        repo = arguments["repo"]
        result = await gh.get_repo_details(repo=repo, username=username)
        return _json(result)

    elif name == "get_readme":
        repo = arguments["repo"]
        text = await gh.get_readme(repo=repo, username=username)
        return _text(text if text else "No README found.")

    elif name == "summarise_readme":
        repo = arguments["repo"]
        readme = await gh.get_readme(repo=repo, username=username)
        summary = await summarise_readme(readme, repo_name=f"{username}/{repo}")
        return _text(summary)

    elif name == "list_issues":
        repo = arguments["repo"]
        state = arguments.get("state", "open")
        per_page = int(arguments.get("per_page", 20))
        result = await gh.list_issues(repo=repo, username=username, state=state, per_page=per_page)
        return _json(result)

    elif name == "get_commits":
        repo = arguments["repo"]
        per_page = int(arguments.get("per_page", 10))
        result = await gh.get_commits(repo=repo, username=username, per_page=per_page)
        return _json(result)

    elif name == "search_repos":
        query = arguments["query"]
        per_page = int(arguments.get("per_page", 10))
        result = await gh.search_repos(query=query, username=username, per_page=per_page)
        return _json(result)

    elif name == "get_user_profile":
        result = await gh.get_user_profile(username=username)
        return _json(result)

    else:
        return _text(f"Unknown tool: {name}")

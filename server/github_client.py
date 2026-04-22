from __future__ import annotations

import base64
import logging
import os
from typing import Any

import httpx

logger = logging.getLogger(__name__)

GITHUB_API = "https://api.github.com"
DEFAULT_USER = os.environ.get("GITHUB_USERNAME", "sanidhya-ai-ml")


def _headers() -> dict[str, str]:
    token = os.environ.get("GITHUB_TOKEN", "")
    h = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


async def list_repos(username: str = DEFAULT_USER, per_page: int = 30) -> list[dict[str, Any]]:
    url = f"{GITHUB_API}/users/{username}/repos"
    params = {"sort": "updated", "per_page": per_page, "type": "owner"}
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(url, headers=_headers(), params=params)
        r.raise_for_status()
        repos = r.json()
    return [
        {
            "name": repo["name"],
            "full_name": repo["full_name"],
            "description": repo["description"],
            "html_url": repo["html_url"],
            "language": repo["language"],
            "stargazers_count": repo["stargazers_count"],
            "forks_count": repo["forks_count"],
            "open_issues_count": repo["open_issues_count"],
            "topics": repo.get("topics", []),
            "updated_at": repo["updated_at"],
            "created_at": repo["created_at"],
            "visibility": repo.get("visibility", "public"),
        }
        for repo in repos
    ]


async def get_repo_details(repo: str, username: str = DEFAULT_USER) -> dict[str, Any]:
    url = f"{GITHUB_API}/repos/{username}/{repo}"
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(url, headers=_headers())
        r.raise_for_status()
        data = r.json()
    return {
        "name": data["name"],
        "full_name": data["full_name"],
        "description": data["description"],
        "html_url": data["html_url"],
        "language": data["language"],
        "stargazers_count": data["stargazers_count"],
        "forks_count": data["forks_count"],
        "open_issues_count": data["open_issues_count"],
        "topics": data.get("topics", []),
        "default_branch": data["default_branch"],
        "size": data["size"],
        "watchers_count": data["watchers_count"],
        "license": data["license"]["name"] if data.get("license") else None,
        "created_at": data["created_at"],
        "updated_at": data["updated_at"],
        "pushed_at": data["pushed_at"],
        "homepage": data.get("homepage"),
    }


async def get_readme(repo: str, username: str = DEFAULT_USER) -> str:
    url = f"{GITHUB_API}/repos/{username}/{repo}/readme"
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(url, headers=_headers())
        if r.status_code == 404:
            return ""
        r.raise_for_status()
        data = r.json()
    content = data.get("content", "")
    if content:
        return base64.b64decode(content).decode("utf-8", errors="replace")
    return ""


async def list_issues(
    repo: str,
    username: str = DEFAULT_USER,
    state: str = "open",
    per_page: int = 20,
) -> list[dict[str, Any]]:
    url = f"{GITHUB_API}/repos/{username}/{repo}/issues"
    params = {"state": state, "per_page": per_page, "sort": "updated"}
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(url, headers=_headers(), params=params)
        r.raise_for_status()
        issues = r.json()
    return [
        {
            "number": issue["number"],
            "title": issue["title"],
            "state": issue["state"],
            "labels": [lbl["name"] for lbl in issue.get("labels", [])],
            "created_at": issue["created_at"],
            "updated_at": issue["updated_at"],
            "html_url": issue["html_url"],
            "body_preview": (issue.get("body") or "")[:300],
            "is_pull_request": "pull_request" in issue,
        }
        for issue in issues
        if "pull_request" not in issue  # exclude PRs
    ]


async def get_commits(
    repo: str,
    username: str = DEFAULT_USER,
    per_page: int = 10,
) -> list[dict[str, Any]]:
    url = f"{GITHUB_API}/repos/{username}/{repo}/commits"
    params = {"per_page": per_page}
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(url, headers=_headers(), params=params)
        r.raise_for_status()
        commits = r.json()
    return [
        {
            "sha": c["sha"][:7],
            "message": c["commit"]["message"].split("\n")[0],
            "author": c["commit"]["author"]["name"],
            "date": c["commit"]["author"]["date"],
            "html_url": c["html_url"],
        }
        for c in commits
    ]


async def search_repos(
    query: str,
    username: str = DEFAULT_USER,
    per_page: int = 10,
) -> list[dict[str, Any]]:
    full_query = f"{query} user:{username}"
    url = f"{GITHUB_API}/search/repositories"
    params = {"q": full_query, "sort": "stars", "per_page": per_page}
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(url, headers=_headers(), params=params)
        r.raise_for_status()
        data = r.json()
    return [
        {
            "name": repo["name"],
            "full_name": repo["full_name"],
            "description": repo["description"],
            "html_url": repo["html_url"],
            "language": repo["language"],
            "stargazers_count": repo["stargazers_count"],
            "topics": repo.get("topics", []),
        }
        for repo in data.get("items", [])
    ]


async def get_user_profile(username: str = DEFAULT_USER) -> dict[str, Any]:
    url = f"{GITHUB_API}/users/{username}"
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(url, headers=_headers())
        r.raise_for_status()
        data = r.json()
    return {
        "login": data["login"],
        "name": data.get("name"),
        "bio": data.get("bio"),
        "location": data.get("location"),
        "public_repos": data["public_repos"],
        "followers": data["followers"],
        "following": data["following"],
        "html_url": data["html_url"],
        "avatar_url": data["avatar_url"],
        "created_at": data["created_at"],
        "blog": data.get("blog"),
        "company": data.get("company"),
    }

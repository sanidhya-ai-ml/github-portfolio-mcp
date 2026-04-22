from __future__ import annotations

import logging
import os

from openai import AsyncOpenAI

logger = logging.getLogger(__name__)

_client: AsyncOpenAI | None = None

SYSTEM_PROMPT = """You are a concise technical writer. Given a GitHub repository README, produce a crisp 3-5 sentence summary covering:
1. What the project does
2. Key technologies / stack used
3. Main features or highlights

Be factual, avoid marketing fluff. If the README is empty, say "No README available."
"""


def _get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(
            api_key=os.environ["GEMINI_API_KEY"],
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        )
    return _client


async def summarise_readme(readme_text: str, repo_name: str = "") -> str:
    if not readme_text.strip():
        return "No README available for this repository."

    # Truncate very long READMEs to stay within token budget
    truncated = readme_text[:8000]
    user_message = f"Repository: {repo_name}\n\nREADME:\n{truncated}"

    try:
        response = await _get_client().chat.completions.create(
            model="gemini-2.0-flash",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message},
            ],
            temperature=0.2,
            max_tokens=300,
        )
        return response.choices[0].message.content.strip()
    except Exception as exc:
        logger.exception("Gemini summarisation failed for %s: %s", repo_name, exc)
        return f"Summary unavailable (API error): {exc}"

"""Blurb drafting: prompt building, variation generation, and local saving."""

from __future__ import annotations

import datetime as dt
import re
from pathlib import Path
from typing import Any

from .client import BlurbClient, BlurbClientError

DEFAULT_VARIATIONS = 3
DEFAULT_OUT_DIR = "blurbs"
DEFAULT_TEMPERATURE = 0.7

SYSTEM_PROMPT = (
    "You are an editor at Asdale Dynamics, LLC. Write book blurbs in plain "
    "English, warm and polished, like a friend explaining something. Never "
    "condescending. Keep each blurb to about 100-150 words."
)


def build_messages(text: str) -> list[dict[str, str]]:
    """Build the chat messages used to request one blurb variation."""
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": (
                "Book description:\n"
                f"{text}\n\n"
                "Write one back-cover book-blurb variation in the style above."
            ),
        },
    ]


def draft_variations(
    client: BlurbClient,
    text: str,
    count: int = DEFAULT_VARIATIONS,
    temperature: float = DEFAULT_TEMPERATURE,
) -> list[dict[str, Any]]:
    """Ask the endpoint for ``count`` blurb variations, one request each."""
    if count < 1:
        raise BlurbClientError("count must be at least 1")
    results: list[dict[str, Any]] = []
    for index in range(1, count + 1):
        content = client.chat(build_messages(text), temperature=temperature).strip()
        results.append({"index": index, "content": content})
    return results


def _slug(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:60] or "book"


def save_variations(
    results: list[dict[str, Any]],
    source: str,
    model: str,
    endpoint: str,
    out_dir: str = DEFAULT_OUT_DIR,
) -> list[Path]:
    """Save each variation as a dated text file under ``out_dir``.

    Returns the list of written file paths.
    """
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc)
    stamp = now.strftime("%Y%m%dT%H%M%S")
    created = now.isoformat()
    written: list[Path] = []
    for result in results:
        index = result["index"]
        content = result["content"]
        filename = f"{stamp}-blurb-{index}-{_slug(source[:30])}.txt"
        target = out_path / filename
        header = [
            f"Book Blurb Variation {index}",
            f"Model: {model}",
            f"Endpoint: {endpoint}",
            f"Created: {created}",
            f"Source: {source}",
            "",
        ]
        target.write_text("\n".join(header) + content + "\n", encoding="utf-8")
        written.append(target)
    return written

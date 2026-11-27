"""HTTP client for OpenAI-compatible chat-completion endpoints (e.g. Ollama)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any


class BlurbClientError(RuntimeError):
    """Raised when the blurb client cannot talk to the endpoint."""


class BlurbClient:
    """Small client for OpenAI-compatible /chat/completions endpoints.

    Default endpoint is a local Ollama instance
    (http://localhost:11434/v1), so no API key or cloud account is needed.
    """

    def __init__(
        self,
        endpoint: str,
        model: str,
        api_key: str | None = None,
        timeout: float = 60.0,
    ) -> None:
        self.endpoint = endpoint.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.timeout = timeout

    def chat(self, messages: list[dict[str, str]], temperature: float = 0.7) -> str:
        """Send a chat-completion request and return the assistant message."""
        url = f"{self.endpoint}/chat/completions"
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "stream": False,
        }
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(url, data=data, method="POST")
        request.add_header("Content-Type", "application/json")
        if self.api_key:
            request.add_header("Authorization", f"Bearer {self.api_key}")
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise BlurbClientError(f"HTTP {exc.code}: {body}") from exc
        except urllib.error.URLError as exc:
            raise BlurbClientError(f"Unable to reach {url}: {exc}") from exc
        try:
            parsed = json.loads(body)
        except json.JSONDecodeError as exc:
            raise BlurbClientError(f"Invalid JSON from endpoint: {body!r}") from exc
        try:
            content = parsed["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise BlurbClientError(f"Unexpected response shape: {body!r}") from exc
        if not isinstance(content, str):
            raise BlurbClientError("Expected a string message content")
        return content

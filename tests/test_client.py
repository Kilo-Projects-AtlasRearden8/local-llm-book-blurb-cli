"""Tests for the blurb client using a mock OpenAI-compatible endpoint."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

import pytest

from blurb_cli.client import BlurbClient, BlurbClientError


class _MockHandler(BaseHTTPRequestHandler):
    """Captures the last request and answers with a fixed chat completion."""

    last_request: dict[str, Any] | None = None
    response_body: dict[str, Any] = {
        "choices": [{"message": {"content": "This is a mock blurb variation."}}]
    }

    def log_message(self, fmt, *args):  # noqa: ARG002 - silence server logs
        pass

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        _MockHandler.last_request = {
            "path": self.path,
            "headers": dict(self.headers),
            "body": json.loads(body),
        }
        payload = json.dumps(self.response_body).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


def _start_mock(port: int = 0) -> tuple[HTTPServer, str, threading.Thread]:
    server = HTTPServer(("127.0.0.1", port), _MockHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, f"http://127.0.0.1:{port}/v1", thread


@pytest.fixture
def mock_endpoint():
    server, url, thread = _start_mock()
    _MockHandler.last_request = None
    yield url
    server.shutdown()


def test_chat_sends_expected_payload(mock_endpoint):
    client = BlurbClient(endpoint=mock_endpoint, model="mock-model")
    content = client.chat(
        [{"role": "user", "content": "Write a blurb."}], temperature=0.7
    )
    assert content == "This is a mock blurb variation."

    request = _MockHandler.last_request
    assert request is not None
    assert request["path"] == "/v1/chat/completions"
    assert request["body"]["model"] == "mock-model"
    assert request["body"]["stream"] is False
    assert request["body"]["temperature"] == 0.7
    assert request["body"]["messages"][0]["role"] == "user"
    assert "Authorization" not in request["headers"]


def test_chat_includes_api_key_when_provided(mock_endpoint):
    client = BlurbClient(
        endpoint=mock_endpoint, model="mock-model", api_key="test-key-123"
    )
    client.chat([{"role": "user", "content": "hi"}])
    assert _MockHandler.last_request is not None
    assert _MockHandler.last_request["headers"]["Authorization"] == "Bearer test-key-123"


def test_chat_raises_on_bad_response(mock_endpoint):
    _MockHandler.response_body = {"not": "choices"}
    client = BlurbClient(endpoint=mock_endpoint, model="mock-model")
    with pytest.raises(BlurbClientError):
        client.chat([{"role": "user", "content": "hi"}])


def test_chat_raises_on_unreachable_endpoint():
    client = BlurbClient(endpoint="http://127.0.0.1:9", model="mock-model")
    with pytest.raises(BlurbClientError):
        client.chat([{"role": "user", "content": "hi"}])

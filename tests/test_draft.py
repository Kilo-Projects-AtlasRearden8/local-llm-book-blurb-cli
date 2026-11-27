"""Tests for blurb drafting and local saving."""

from __future__ import annotations

from pathlib import Path

import pytest

from blurb_cli.client import BlurbClient, BlurbClientError
from blurb_cli.draft import DEFAULT_OUT_DIR, build_messages, draft_variations, save_variations


class _FakeClient:
    def __init__(self, contents):
        self._contents = contents
        self.calls = 0
        self.temperatures = []

    def chat(self, messages, temperature=0.7):
        self.calls += 1
        self.temperatures.append(temperature)
        assert messages[0]["role"] == "system"
        assert "Asdale Dynamics" in messages[0]["content"]
        return self._contents.pop(0)


def test_build_messages_contains_source_text():
    messages = build_messages("A nurse explains AI like a friend.")
    assert any("A nurse explains AI like a friend." in m["content"] for m in messages)


def test_draft_variations_returns_indexed_results(tmp_path):
    client = _FakeClient(["Blurb one.", "Blurb two."])
    results = draft_variations(client, "source text", count=2)
    assert client.calls == 2
    assert [r["index"] for r in results] == [1, 2]
    assert [r["content"] for r in results] == ["Blurb one.", "Blurb two."]


def test_draft_variations_passes_temperature():
    client = _FakeClient(["Blurb one.", "Blurb two."])
    draft_variations(client, "source text", count=2, temperature=0.3)
    assert client.temperatures == [0.3, 0.3]


def test_draft_variations_rejects_zero_count():
    client = _FakeClient(["x"])
    with pytest.raises(BlurbClientError):
        draft_variations(client, "source text", count=0)


def test_save_variations_writes_dated_files(tmp_path):
    client = _FakeClient(["Variation content here."])
    results = draft_variations(client, "The Massive AI Manual", count=1)
    out_dir = tmp_path / DEFAULT_OUT_DIR
    written = save_variations(
        results, source="The Massive AI Manual", model="mock-model",
        endpoint="http://127.0.0.1:1/v1", out_dir=str(out_dir),
    )
    assert len(written) == 1
    path = written[0]
    assert path.exists()
    text = path.read_text(encoding="utf-8")
    assert "Variation content here." in text
    assert "Model: mock-model" in text
    assert "Endpoint: http://127.0.0.1:1/v1" in text
    assert "Source: The Massive AI Manual" in text
    assert "Created:" in text

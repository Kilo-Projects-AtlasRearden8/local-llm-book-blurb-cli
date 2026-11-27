"""Command-line interface for book-blurb drafting."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from .client import BlurbClient, BlurbClientError
from .draft import (
    DEFAULT_OUT_DIR,
    DEFAULT_TEMPERATURE,
    DEFAULT_VARIATIONS,
    draft_variations,
    save_variations,
)

DEFAULT_ENDPOINT = "http://localhost:11434/v1"
DEFAULT_MODEL = "llama3.2"
DEFAULT_CONFIG = Path.home() / ".config" / "book-blurb" / "config.json"


def _load_config(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"warning: could not read config {path}: {exc}", file=sys.stderr)
        return {}


def _read_input(text: Optional[str], file: Optional[str]) -> str:
    if file:
        try:
            return Path(file).read_text(encoding="utf-8").strip()
        except OSError as exc:
            print(f"error: cannot read {file}: {exc}", file=sys.stderr)
            sys.exit(2)
    if text:
        return text.strip()
    print("error: provide --text or --file", file=sys.stderr)
    sys.exit(2)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="book-blurb",
        description="Draft book-blurb variations with a local LLM endpoint (default Ollama).",
    )
    parser.add_argument(
        "--config",
        default=str(DEFAULT_CONFIG),
        help=f"config file path (default {DEFAULT_CONFIG})",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    draft = sub.add_parser("draft", help="Draft book-blurb variations")
    draft.add_argument("--text", help="Book description / manuscript excerpt")
    draft.add_argument("--file", help="Read book description from this file")
    draft.add_argument(
        "--variations",
        type=int,
        default=DEFAULT_VARIATIONS,
        help=f"number of variations (default {DEFAULT_VARIATIONS})",
    )
    draft.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"model name (default {DEFAULT_MODEL})",
    )
    draft.add_argument(
        "--endpoint",
        default=DEFAULT_ENDPOINT,
        help=f"OpenAI-compatible base URL (default {DEFAULT_ENDPOINT})",
    )
    draft.add_argument(
        "--api-key",
        default=None,
        help="API key if the endpoint requires one (Ollama does not)",
    )
    draft.add_argument(
        "--out",
        default=DEFAULT_OUT_DIR,
        help=f"output directory for saved blurbs (default {DEFAULT_OUT_DIR})",
    )
    draft.add_argument(
        "--temperature",
        type=float,
        default=DEFAULT_TEMPERATURE,
        help=f"creativity (0.0-1.0, default {DEFAULT_TEMPERATURE})",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    config = _load_config(Path(args.config))
    endpoint = args.endpoint or config.get("endpoint", DEFAULT_ENDPOINT)
    model = args.model or config.get("model", DEFAULT_MODEL)
    api_key = args.api_key or config.get("api_key")
    variations = args.variations or config.get("variations", DEFAULT_VARIATIONS)
    temperature = args.temperature or config.get("temperature", DEFAULT_TEMPERATURE)
    out_dir = args.out or config.get("out_dir", DEFAULT_OUT_DIR)

    text = _read_input(args.text, args.file)

    client = BlurbClient(endpoint=endpoint, model=model, api_key=api_key)
    try:
        results = draft_variations(client, text, count=variations, temperature=temperature)
    except BlurbClientError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    written = save_variations(
        results, source=args.file or args.text or "stdin", model=model,
        endpoint=endpoint, out_dir=out_dir,
    )

    print(f"Drafted {len(written)} blurb variation(s) into {out_dir}:")
    for path in written:
        print(f"  {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

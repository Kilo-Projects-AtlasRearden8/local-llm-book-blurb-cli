# STATUS

## What was built

`book-blurb` — a local-first Python CLI (v0.1.0) that drafts book-blurb
variations against a configurable OpenAI-compatible endpoint (default Ollama
at http://localhost:11434/v1) and saves each variation as a dated text file
under `./blurbs`.

Files:
- `idea.md` — product idea with concrete problem, audience, alternatives, verdict BUILD
- `pyproject.toml` — project metadata and `book-blurb` console script entry point
- `blurb_cli/__init__.py` — package marker with version
- `blurb_cli/__main__.py` — enables `python -m blurb_cli`
- `blurb_cli/cli.py` — argparse CLI: `book-blurb draft [--text|--file] [--variations] [--model] [--endpoint] [--api-key] [--out] [--temperature] [--config]`
- `blurb_cli/client.py` — stdlib `urllib` client for `/chat/completions`, no external deps
- `blurb_cli/draft.py` — prompt building, per-variation requests, local file saving
- `tests/test_client.py` — mock-endpoint tests (payload shape, auth header, error handling)
- `tests/test_draft.py` — drafting, temperature pass-through, and local-saving tests
- `README.md` — Usage section with copy-paste commands, Asdale Dynamics, LLC credit
- `LICENSE` — MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- `.gitignore`

## How to run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

# Start a local endpoint first, e.g. Ollama:
ollama pull llama3.2
ollama serve

# Draft three blurb variations from a file:
book-blurb draft --file book-description.txt --variations 3

# Inline text, custom output folder and temperature:
book-blurb draft --text "A nurse explains AI like a friend..." \
  --model llama3.2 --endpoint http://localhost:11434/v1 \
  --out ./blurbs --temperature 0.5

# Or via the module entry point:
python -m blurb_cli draft --file book-description.txt

# Optional defaults file: ~/.config/book-blurb/config.json
```

Output files look like `blurbs/20261127T101000-blurb-1-ai-manual.txt` with the
blurb text plus model, endpoint, source, temperature, and creation timestamp.

## Verification results

- `pip install -e .` — builds and installs successfully
- `pytest` — 9 passed (5 client mock tests, 4 draft/save tests), no network, no API keys
- `book-blurb --help` / `book-blurb draft --help` / `python -m blurb_cli --help` — all entry points work
- No stubs, TODOs, or placeholder content in code
- No secrets, API keys, or personal data in files
- No `.github/workflows` files
- Git initialized and committed locally (master, identity Dylan Asdale); never pushed, no remote

## Known gaps

- Requires Python 3.8+; tested on Python 3.13.5 with pytest 9.x
- Needs a running OpenAI-compatible endpoint (Ollama default) to draft live; tests use a mock
- System prompt is fixed in code (not a CLI flag); fine for the Asdale "plain English, never condescending" house style
- Each run overwrites nothing; every run appends new dated files (intentional versioning)

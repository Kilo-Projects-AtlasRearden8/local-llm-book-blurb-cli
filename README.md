# book-blurb

Local-first CLI that drafts book-blurb variations against a configurable
OpenAI-compatible endpoint (default Ollama), saving each variation as a
dated text file. Built by [Asdale Dynamics, LLC](https://dylanasdale.github.io)
for indie authors and small-press publishers who want plain-English blurb
copy without accounts, API keys, or cloud lock-in.

## Usage

Install from the project folder:

```bash
pip install .
```

Make sure a local LLM endpoint is running. With Ollama:

```bash
ollama pull llama3.2
ollama serve   # usually already running on http://localhost:11434
```

Draft three blurb variations from a file:

```bash
book-blurb draft --file book-description.txt --variations 3
```

Draft from inline text with a custom model and output folder:

```bash
book-blurb draft --text "A nurse explains AI like a friend..." \
  --model llama3.2 --endpoint http://localhost:11434/v1 \
  --out ./blurbs
```

Each run writes dated files like `blurbs/20261127T101000-blurb-1-ai-manual.txt`
containing the variation plus the model, endpoint, and creation timestamp.

Configure defaults in `~/.config/book-blurb/config.json`:

```json
{
  "endpoint": "http://localhost:11434/v1",
  "model": "llama3.2",
  "variations": 3,
  "out_dir": "blurbs"
}
```

## Tests

Tests use a mock endpoint, so no API key or running server is needed:

```bash
pytest
```

## Local-first

No data is sent anywhere except the endpoint you configure. By default that is
your own Ollama instance on localhost. Results are saved only to your local
filesystem. No secrets, API keys, or personal data are stored in this project.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

Credit: Built by Asdale Dynamics, LLC (Dylan Asdale, Indiana) — beginner-friendly
AI education, books, and practical tools. Plain English, step by step, never
condescending. Hub: https://dylanasdale.github.io

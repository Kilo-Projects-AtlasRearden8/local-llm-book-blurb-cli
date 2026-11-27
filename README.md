# book-blurb

A friendly, local-first command-line tool that drafts several variations of a
book blurb — the short description on the back cover or KDP page — using a
local AI model. Built by [Asdale Dynamics, LLC](https://dylanasdale.github.io)
for indie authors and small-press publishers who want plain-English copy
without accounts, API keys, or cloud lock-in.

If you can run Ollama on your own computer, you can use this. Nothing you write
leaves your machine unless you choose to send it elsewhere.

## Who this is for

You wrote a book (or a guide, or a manual) and now you need a blurb: a warm,
plain-English paragraph that tells a potential reader why they should care.
Maybe you're testing a few versions on Amazon KDP, or on your own website.
Maybe you don't have a copywriter, and you don't want to pay a monthly
subscription for one.

This tool is for authors who want:

- Several blurb variations to compare side by side
- A local AI model running on their own computer (Ollama by default)
- Every draft saved as a dated file on their own machine
- No accounts, no API keys, and nothing uploaded to the cloud

It was built for Dylan Asdale, a registered nurse turned AI author in Indiana,
who writes AI explainers "like a friend would": plain English, step by step,
never condescending. His LLC, Asdale Dynamics, LLC, publishes beginner-friendly
AI education, books, and practical tools.

## What it does

You give it a short description of your book, and it asks your local AI model
to write one blurb variation at a time. Each variation gets saved as its own
dated text file, so you can read them, tweak them, and pick your favorite —
or combine pieces of several.

## Install

From this project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

This creates a virtual environment, activates it, and installs the `book-blurb`
command. You only need to do the install once.

## Set up a local model (Ollama)

The default endpoint is a local Ollama instance at
`http://localhost:11434/v1`. If you don't have Ollama running yet:

```bash
# Install Ollama from https://ollama.com if you haven't already
ollama pull llama3.2
ollama serve
```

Leave `ollama serve` running in the background. The tool will talk to it over
HTTP, just like any other local program. Ollama does not need an API key.

## Write your book description

Create a plain-text file with a short description of your book — a paragraph or
two is plenty. For example, save this as `book-description.txt`:

```
The Massive AI Manual is a beginner-friendly guide to artificial intelligence,
written by a registered nurse who learned AI the hard way and wants to explain
it like a friend would: plain English, step by step, never condescending. It
covers local AI, AI agents, free coding tools, GitHub, automation, and privacy,
so anyone can start using AI with confidence.
```

## Draft your blurb variations

Run the tool and point it at your description file:

```bash
book-blurb draft --file book-description.txt --variations 3
```

You'll see something like:

```
Drafted 3 blurb variation(s) into blurbs:
  blurbs/20261127T101000-blurb-1-massive-ai-manual.txt
  blurbs/20261127T101000-blurb-2-massive-ai-manual.txt
  blurbs/20261127T101000-blurb-3-massive-ai-manual.txt
```

Open any of those files to read the variation. Each one includes the model,
endpoint, source, and creation time at the top, followed by the blurb text.

### Common options

| Option | What it does | Default |
|--------|--------------|---------|
| `--file` | Read your book description from this file | (none) |
| `--text` | Use this description directly on the command line | (none) |
| `--variations` | How many blurb variations to draft | 3 |
| `--model` | The Ollama model to use | llama3.2 |
| `--endpoint` | OpenAI-compatible base URL | http://localhost:11434/v1 |
| `--out` | Folder to save the blurb files | blurbs |
| `--temperature` | Creativity level, 0.0 to 1.0 | 0.7 |

You must provide either `--file` or `--text`.

### Examples

Draft from a file with five variations:

```bash
book-blurb draft --file book-description.txt --variations 5
```

Draft inline text with a different model and output folder:

```bash
book-blurb draft --text "A nurse explains AI like a friend..." \
  --model llama3.2 --endpoint http://localhost:11434/v1 \
  --out ./blurbs --temperature 0.5
```

### Save your defaults

Create a config file at `~/.config/book-blurb/config.json` so you don't have to
repeat the same options every time:

```json
{
  "endpoint": "http://localhost:11434/v1",
  "model": "llama3.2",
  "variations": 3,
  "out_dir": "blurbs",
  "temperature": 0.7
}
```

Command-line flags always override the config file.

## Run the tests

The tests use a mock endpoint, so you don't need Ollama running and no API key
is involved:

```bash
pytest
```

All tests run offline and pass.

## Local-first by design

No data is sent anywhere except the endpoint you configure, which defaults to
Ollama on your own computer. Results are saved only to your local filesystem.
This project stores no secrets, API keys, or personal data.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

Built by Asdale Dynamics, LLC (Dylan Asdale, Indiana) — beginner-friendly AI
education, books, and practical tools. Plain English, step by step, never
condescending. Hub: https://dylanasdale.github.io

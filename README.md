# AieMaTour-Agent

A small, deliberately simple first version of an agent that explores the AieMaTour repository and keeps useful observations across restarts.

## What V0 does

- Scans a local repository in **read-only** mode.
- Records a compact inventory of files and basic metadata.
- Stores observations in a local SQLite database.
- Retrieves the latest saved observations after the agent is restarted.
- Provides a small command-line interface.

V0 does **not** call an LLM, modify source files, create Git branches, or make autonomous code changes. Those capabilities can be considered only after this first step has been validated.

## Requirements

- Python 3.11 or newer
- [uv](https://docs.astral.sh/uv/)

## Install

```bash
uv sync --extra dev
```

## Explore a repository

```bash
uv run aia scan /path/to/aiematour
```

By default, the memory database is created at `.aiematour-agent/memory.sqlite3` inside this project. You can choose another location:

```bash
uv run aia scan /path/to/aiematour --db ./data/memory.sqlite3
```

## Read saved observations

```bash
uv run aia memory
uv run aia memory --db ./data/memory.sqlite3 --limit 20
```

## Run tests and lint

```bash
uv run pytest
uv run ruff check .
```

## Safety and scope

The scanner only reads files. It skips common generated, virtual-environment, VCS, cache, and secret-bearing paths. It does not follow symlinks. The memory database is local and should not be committed if it contains information you do not want in Git.

See `docs/` for the initial design, operating rules, and first experiment.

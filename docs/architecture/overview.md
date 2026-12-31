# Architecture overview — V0

## Purpose

V0 is a small repository explorer with persistent observations. It is intentionally not an autonomous software engineer.

## Components

- `scanner.py`: read-only filesystem inventory; no file content is sent anywhere.
- `models.py`: immutable data structures for observations and scan summaries.
- `memory.py`: SQLite persistence for scan history and file metadata.
- `agent.py`: small orchestration layer connecting scanning and memory.
- `cli.py`: command-line entry points.

## Data flow

```text
CLI command
    -> RepositoryAgent
        -> scan_repository (read-only)
        -> MemoryStore.save_scan

Later process / CLI invocation
    -> MemoryStore.latest_scans
```

## Deliberate limitations

- No LLM integration.
- No semantic understanding of source code yet.
- No source-file content storage.
- No write access to the target repository.
- No automatic self-modification.

These are intentional boundaries for the first validation step.

# Roadmap

## V0 — Repository inventory and persistent observations

- [x] Read-only file inventory
- [x] SQLite persistence
- [x] CLI commands
- [x] Unit tests
- [ ] Run against the real AieMaTour repository and record results

## V0.1 — Compare observations across scans

Possible next step after V0 validation: detect added, removed, and changed files between scans. Keep this deterministic and testable.

## V0.2 — Add a first semantic analysis capability

Only after the persistence experiment succeeds: introduce a narrowly scoped analysis (for example, summarize project structure from selected documentation) and store its provenance separately from raw observations.

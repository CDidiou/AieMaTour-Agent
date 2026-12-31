# Roadmap

## V0 — Repository inventory and persistent observations

- [x] Read-only file inventory
- [x] SQLite persistence
- [x] CLI commands
- [x] Unit tests

## V0.2 — Structural understanding and change detection

- [x] Compare the two latest inventories (added, removed, size-changed paths)
- [x] Parse Python source with `ast` without importing or executing it
- [x] Extract modules, imports, classes, functions and syntax errors
- [x] Extract Markdown headings
- [x] Persist analysis separately, linked to the scan that produced it
- [x] CLI commands for changes, analysis and reports

Limits: static structural analysis, not semantic understanding. Import resolution is conservative. Files larger than 1 MiB are skipped.

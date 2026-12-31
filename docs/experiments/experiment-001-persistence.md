# Experiment 001 — Persistence across restarts

## Question

Can the agent record observations about AieMaTour and retrieve them in a later process without scanning the repository again?

## Procedure

1. Run `uv run aia scan /path/to/aiematour`.
2. Stop the process.
3. Run `uv run aia memory` in a new process.
4. Check that the saved scan summary is available.
5. Optionally inspect the database using SQLite tooling.

## Success criteria

- The scan completes without modifying the target repository.
- A scan summary is stored in SQLite.
- A new process can retrieve the saved summary.
- Unit tests pass.

## What this experiment does not prove

It proves persistence of recorded observations, not semantic understanding, learning, emergence of a bubble, or autonomous growth.

## Results

Not yet run. Record date, environment, commands, observations, and issues here after execution.

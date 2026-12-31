"""Orchestration for the first, intentionally small agent."""

from pathlib import Path

from .memory import MemoryStore
from .models import ScanResult
from .scanner import scan_repository


class RepositoryAgent:
    """Explore a repository and retain a compact record of what was observed."""

    def __init__(self, database_path: str | Path) -> None:
        self.memory = MemoryStore(database_path)

    def explore(self, repository: str | Path) -> ScanResult:
        result = scan_repository(repository)
        self.memory.save_scan(result)
        return result

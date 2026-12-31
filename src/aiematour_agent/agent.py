"""Orchestration for repository observation and analysis."""

from pathlib import Path

from .analyzer import analyze_repository
from .memory import MemoryStore
from .models import ScanResult
from .scanner import scan_repository


class RepositoryAgent:
    """Explore a repository and retain structured observations."""

    def __init__(self, database_path: str | Path) -> None:
        self.memory = MemoryStore(database_path)

    def explore(self, repository: str | Path) -> ScanResult:
        result = scan_repository(repository)
        self.memory.save_scan(result)
        return result

    def analyze(self, repository: str | Path) -> dict:
        root = Path(repository).expanduser().resolve()
        scans = self.memory.latest_scans(10000)
        scan = next((item for item in scans if item["repository_path"] == str(root)), None)
        if scan is None:
            raise RuntimeError("Run 'aia scan' for this repository before analysis.")
        report = analyze_repository(root)
        self.memory.save_analysis(scan["id"], report["analyzed_at"], report)
        return report

from datetime import UTC, datetime, timedelta
from pathlib import Path

from aiematour_agent.memory import MemoryStore
from aiematour_agent.models import FileObservation, ScanResult


def test_compare_latest_scans(tmp_path: Path) -> None:
    store = MemoryStore(tmp_path / "memory.sqlite3")
    repo = str(tmp_path / "repo")
    store.save_scan(ScanResult(repo, datetime.now(UTC), (
        FileObservation("keep.py", ".py", 10), FileObservation("remove.py", ".py", 5),
    )))
    store.save_scan(ScanResult(repo, datetime.now(UTC) + timedelta(seconds=1), (
        FileObservation("keep.py", ".py", 11), FileObservation("add.md", ".md", 3),
    )))
    assert store.compare_latest_scans(repo) == {
        "added": ["add.md"], "removed": ["remove.py"], "changed": ["keep.py"],
    }

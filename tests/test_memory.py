from datetime import UTC, datetime
from pathlib import Path

import pytest

from aiematour_agent.memory import MemoryStore
from aiematour_agent.models import FileObservation, ScanResult


def sample_scan(path: str = "/tmp/repo") -> ScanResult:
    return ScanResult(
        repository_path=path,
        scanned_at=datetime(2026, 1, 1, tzinfo=UTC),
        files=(
            FileObservation("README.md", ".md", 42),
            FileObservation("src/app.py", ".py", 100),
        ),
    )


def test_save_and_read_scan_after_reopening_store(tmp_path: Path) -> None:
    db_path = tmp_path / "memory.sqlite3"
    first_store = MemoryStore(db_path)
    scan_id = first_store.save_scan(sample_scan())

    second_store = MemoryStore(db_path)
    scans = second_store.latest_scans()

    assert scans[0]["id"] == scan_id
    assert scans[0]["file_count"] == 2
    files = second_store.latest_file_observations("/tmp/repo")
    assert [item["relative_path"] for item in files] == ["README.md", "src/app.py"]


def test_latest_scans_requires_positive_limit(tmp_path: Path) -> None:
    store = MemoryStore(tmp_path / "memory.sqlite3")
    with pytest.raises(ValueError):
        store.latest_scans(0)

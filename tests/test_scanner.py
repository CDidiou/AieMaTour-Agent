from pathlib import Path

import pytest

from aiematour_agent.scanner import scan_repository


def test_scan_lists_files_and_skips_generated_and_secret_paths(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("hello", encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("print('hi')", encoding="utf-8")
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".venv" / "ignored.py").write_text("ignored", encoding="utf-8")
    (tmp_path / ".env").write_text("SECRET=value", encoding="utf-8")

    result = scan_repository(tmp_path)

    assert result.file_count == 2
    assert [item.relative_path for item in result.files] == ["README.md", "src/main.py"]


def test_scan_rejects_missing_path(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        scan_repository(tmp_path / "missing")


def test_scan_rejects_file_path(tmp_path: Path) -> None:
    file_path = tmp_path / "file.txt"
    file_path.write_text("x", encoding="utf-8")
    with pytest.raises(NotADirectoryError):
        scan_repository(file_path)

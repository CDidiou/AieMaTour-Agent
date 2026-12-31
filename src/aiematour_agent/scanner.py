"""Read-only repository scanner."""

from datetime import UTC, datetime
from pathlib import Path

from .models import FileObservation, ScanResult

IGNORED_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    "node_modules",
    "dist",
    "build",
    ".mypy_cache",
}
IGNORED_FILES = {".env", ".env.local", ".env.production", "id_rsa", "id_ed25519"}


def scan_repository(repository: str | Path) -> ScanResult:
    """Inventory regular files without reading their contents or following symlinks."""
    root = Path(repository).expanduser().resolve()
    if not root.exists():
        raise FileNotFoundError(f"Repository path does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Repository path is not a directory: {root}")

    observations: list[FileObservation] = []
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if any(part in IGNORED_DIRS for part in relative.parts):
            continue
        if path.is_symlink() or not path.is_file():
            continue
        if path.name in IGNORED_FILES or path.name.startswith(".env."):
            continue
        try:
            size = path.stat().st_size
        except OSError:
            # Files can disappear or become inaccessible while a scan is running.
            continue
        observations.append(
            FileObservation(
                relative_path=relative.as_posix(),
                suffix=path.suffix.lower(),
                size_bytes=size,
            )
        )

    return ScanResult(
        repository_path=str(root),
        scanned_at=datetime.now(UTC),
        files=tuple(observations),
    )

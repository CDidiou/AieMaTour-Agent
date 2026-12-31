"""Small data structures used by the first agent prototype."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class FileObservation:
    """A read-only observation about one repository file."""

    relative_path: str
    suffix: str
    size_bytes: int


@dataclass(frozen=True, slots=True)
class ScanResult:
    """Summary of one repository scan."""

    repository_path: str
    scanned_at: datetime
    files: tuple[FileObservation, ...]

    @property
    def file_count(self) -> int:
        return len(self.files)

    @property
    def total_size_bytes(self) -> int:
        return sum(item.size_bytes for item in self.files)

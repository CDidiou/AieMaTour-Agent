"""SQLite persistence for observations."""

import json
import sqlite3
from pathlib import Path
from typing import Any

from .models import ScanResult


class MemoryStore:
    """Store scan summaries and file observations in a local SQLite database."""

    def __init__(self, database_path: str | Path) -> None:
        self.path = Path(database_path).expanduser()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS scans (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    repository_path TEXT NOT NULL,
                    scanned_at TEXT NOT NULL,
                    file_count INTEGER NOT NULL,
                    total_size_bytes INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS file_observations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    scan_id INTEGER NOT NULL REFERENCES scans(id) ON DELETE CASCADE,
                    relative_path TEXT NOT NULL,
                    suffix TEXT NOT NULL,
                    size_bytes INTEGER NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_scans_repository
                    ON scans(repository_path, scanned_at DESC);
                CREATE TABLE IF NOT EXISTS repository_analyses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    scan_id INTEGER NOT NULL REFERENCES scans(id) ON DELETE CASCADE,
                    analyzed_at TEXT NOT NULL,
                    payload_json TEXT NOT NULL
                );
                """
            )

    def save_scan(self, result: ScanResult) -> int:
        """Persist one scan and return its database identifier."""
        with self._connect() as connection:
            cursor = connection.execute(
                """INSERT INTO scans
                   (repository_path, scanned_at, file_count, total_size_bytes)
                   VALUES (?, ?, ?, ?)""",
                (
                    result.repository_path,
                    result.scanned_at.isoformat(),
                    result.file_count,
                    result.total_size_bytes,
                ),
            )
            scan_id = int(cursor.lastrowid)
            connection.executemany(
                """INSERT INTO file_observations
                   (scan_id, relative_path, suffix, size_bytes)
                   VALUES (?, ?, ?, ?)""",
                [
                    (scan_id, item.relative_path, item.suffix, item.size_bytes)
                    for item in result.files
                ],
            )
            return scan_id

    def latest_scans(self, limit: int = 10) -> list[dict[str, Any]]:
        """Return recent scan summaries, newest first."""
        if limit < 1:
            raise ValueError("limit must be at least 1")
        with self._connect() as connection:
            rows = connection.execute(
                """SELECT id, repository_path, scanned_at, file_count, total_size_bytes
                   FROM scans ORDER BY scanned_at DESC, id DESC LIMIT ?""",
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def latest_file_observations(self, repository_path: str) -> list[dict[str, Any]]:
        """Return file observations from the latest scan of a repository."""
        with self._connect() as connection:
            scan = connection.execute(
                """SELECT id FROM scans WHERE repository_path = ?
                   ORDER BY scanned_at DESC, id DESC LIMIT 1""",
                (repository_path,),
            ).fetchone()
            if scan is None:
                return []
            rows = connection.execute(
                """SELECT relative_path, suffix, size_bytes FROM file_observations
                   WHERE scan_id = ? ORDER BY relative_path""",
                (scan["id"],),
            ).fetchall()
        return [dict(row) for row in rows]

    def export_latest_summary(self, limit: int = 10) -> str:
        """Return recent memory as formatted JSON for inspection."""
        return json.dumps(self.latest_scans(limit), ensure_ascii=False, indent=2)


    def previous_file_observations(self, repository_path: str) -> list[dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute(
                """SELECT relative_path, suffix, size_bytes FROM file_observations
                   WHERE scan_id = (SELECT id FROM scans WHERE repository_path = ?
                   ORDER BY scanned_at DESC, id DESC LIMIT 1 OFFSET 1)
                   ORDER BY relative_path""", (repository_path,)
            ).fetchall()
        return [dict(row) for row in rows]

    def compare_latest_scans(self, repository_path: str) -> dict[str, list[str]]:
        previous = {x["relative_path"]: x for x in self.previous_file_observations(repository_path)}
        current = {x["relative_path"]: x for x in self.latest_file_observations(repository_path)}
        return {
            "added": sorted(current.keys() - previous.keys()),
            "removed": sorted(previous.keys() - current.keys()),
            "changed": sorted(p for p in current.keys() & previous.keys()
                              if current[p]["size_bytes"] != previous[p]["size_bytes"]),
        }

    def save_analysis(self, scan_id: int, analyzed_at: str, payload: dict[str, Any]) -> int:
        with self._connect() as connection:
            cursor = connection.execute(
                "INSERT INTO repository_analyses (scan_id, analyzed_at, payload_json) VALUES (?, ?, ?)",
                (scan_id, analyzed_at, json.dumps(payload, ensure_ascii=False)),
            )
            return int(cursor.lastrowid)

    def latest_analysis(self, repository_path: str) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                """SELECT a.scan_id, a.analyzed_at, a.payload_json FROM repository_analyses a
                   JOIN scans s ON s.id = a.scan_id WHERE s.repository_path = ?
                   ORDER BY s.scanned_at DESC, s.id DESC, a.id DESC LIMIT 1""",
                (repository_path,),
            ).fetchone()
        if row is None:
            return None
        return {"scan_id": row["scan_id"], "analyzed_at": row["analyzed_at"],
                "payload": json.loads(row["payload_json"])}

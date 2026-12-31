"""Command-line interface."""

import argparse
from pathlib import Path

from .agent import RepositoryAgent
from .memory import MemoryStore

DEFAULT_DB = Path(".aiematour-agent/memory.sqlite3")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="aia", description="AieMaTour-Agent V0")
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan_parser = subparsers.add_parser("scan", help="inventory a repository (read-only)")
    scan_parser.add_argument("repository", type=Path)
    scan_parser.add_argument("--db", type=Path, default=DEFAULT_DB)

    memory_parser = subparsers.add_parser("memory", help="show saved scan summaries")
    memory_parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    memory_parser.add_argument("--limit", type=int, default=10)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "scan":
        agent = RepositoryAgent(args.db)
        result = agent.explore(args.repository)
        print(f"Repository: {result.repository_path}")
        print(f"Files observed: {result.file_count}")
        print(f"Total size: {result.total_size_bytes:,} bytes")
        print(f"Saved memory: {args.db}")
    elif args.command == "memory":
        store = MemoryStore(args.db)
        scans = store.latest_scans(args.limit)
        if not scans:
            print("No observations saved yet. Run: aia scan /path/to/aiematour")
            return
        for scan in scans:
            print(
                f"#{scan['id']}  {scan['scanned_at']}  "
                f"{scan['file_count']} files  {scan['repository_path']}"
            )

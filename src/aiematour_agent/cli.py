"""Command-line interface."""

import argparse
from pathlib import Path

from .agent import RepositoryAgent
from .memory import MemoryStore

DEFAULT_DB = Path(".aiematour-agent/memory.sqlite3")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="aia", description="AieMaTour-Agent V0.2")
    sub = parser.add_subparsers(dest="command", required=True)
    scan = sub.add_parser("scan", help="inventory a repository (read-only)")
    scan.add_argument("repository", type=Path)
    scan.add_argument("--db", type=Path, default=DEFAULT_DB)
    memory = sub.add_parser("memory", help="show saved scan summaries")
    memory.add_argument("--db", type=Path, default=DEFAULT_DB)
    memory.add_argument("--limit", type=int, default=10)
    changes = sub.add_parser("changes", help="compare the two latest scans")
    changes.add_argument("repository", type=Path)
    changes.add_argument("--db", type=Path, default=DEFAULT_DB)
    analyze = sub.add_parser("analyze", help="analyze Python and Markdown structure")
    analyze.add_argument("repository", type=Path)
    analyze.add_argument("--db", type=Path, default=DEFAULT_DB)
    report = sub.add_parser("report", help="show latest saved analysis")
    report.add_argument("repository", type=Path)
    report.add_argument("--db", type=Path, default=DEFAULT_DB)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "scan":
        result = RepositoryAgent(args.db).explore(args.repository)
        print(f"Repository: {result.repository_path}")
        print(f"Files observed: {result.file_count}")
        print(f"Total size: {result.total_size_bytes:,} bytes")
        print(f"Saved memory: {args.db}")
    elif args.command == "memory":
        scans = MemoryStore(args.db).latest_scans(args.limit)
        if not scans:
            print("No observations saved yet. Run: aia scan /path/to/aiematour")
            return
        for item in scans:
            print(f"#{item['id']}  {item['scanned_at']}  {item['file_count']} files  {item['repository_path']}")
    elif args.command == "changes":
        root = str(args.repository.expanduser().resolve())
        changes = MemoryStore(args.db).compare_latest_scans(root)
        for label, paths in changes.items():
            print(f"{label.title()}: {len(paths)}")
            for path in paths:
                print(f"  {path}")
    elif args.command == "analyze":
        result = RepositoryAgent(args.db).analyze(args.repository)
        for key, value in result["summary"].items():
            print(f"{key.replace('_', ' ').title()}: {value}")
        print(f"Syntax errors: {len(result['parse_errors'])}")
        print(f"Analysis saved: {args.db}")
    elif args.command == "report":
        root = str(args.repository.expanduser().resolve())
        report = MemoryStore(args.db).latest_analysis(root)
        if report is None:
            print("No analysis found. Run: aia analyze /path/to/repository")
            return
        print(f"Analysis from scan #{report['scan_id']} ({report['analyzed_at']})")
        for key, value in report["payload"]["summary"].items():
            print(f"{key.replace('_', ' ').title()}: {value}")
        print(f"Unresolved imports: {len(report['payload']['unresolved_imports'])}")

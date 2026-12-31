from pathlib import Path

from aiematour_agent.analyzer import analyze_repository


def test_analyzer_extracts_python_and_markdown_structure(tmp_path: Path) -> None:
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "__init__.py").write_text("from .core import Thing\n", encoding="utf-8")
    (tmp_path / "pkg" / "core.py").write_text(
        "class Thing:\n    def run(self):\n        return 1\ndef helper():\n    pass\n",
        encoding="utf-8",
    )
    (tmp_path / "README.md").write_text("# Project\n## Design\n", encoding="utf-8")
    result = analyze_repository(tmp_path)
    assert result["summary"]["python_files"] == 2
    assert result["summary"]["classes"] == 1
    assert result["summary"]["functions"] == 2
    assert [item["title"] for item in result["markdown_headings"]] == ["Project", "Design"]


def test_analyzer_reports_syntax_error(tmp_path: Path) -> None:
    (tmp_path / "broken.py").write_text("def unfinished(:\n", encoding="utf-8")
    assert analyze_repository(tmp_path)["parse_errors"][0]["file"] == "broken.py"

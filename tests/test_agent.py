from pathlib import Path

from aiematour_agent.agent import RepositoryAgent


def test_agent_explores_and_persists_repository(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "README.md").write_text("AieMaTour", encoding="utf-8")

    agent = RepositoryAgent(tmp_path / "agent.sqlite3")
    result = agent.explore(repo)

    assert result.file_count == 1
    assert agent.memory.latest_scans()[0]["file_count"] == 1

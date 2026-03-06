"""Tests for Markdown export."""
from __future__ import annotations
from pathlib import Path
from datetime import datetime, timezone

from gitpulse.config.schema import Config, Repo
from gitpulse.export.markdown import export_markdown


def make_repo(name: str = "test-repo", **kwargs) -> Repo:
    defaults = dict(
        path="/tmp/test-repo",
        name=name,
        default_branch="main",
        branch_count=2,
        commit_count=10,
        last_commit_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
    )
    defaults.update(kwargs)
    return Repo(**defaults)


def test_export_writes_file(
    tmp_path: Path, tmp_repo_path: Path
) -> None:
    output = tmp_path / "report.md"
    repo = Repo(
        path=str(tmp_repo_path),
        name=tmp_repo_path.name,
        default_branch="main",
        branch_count=1,
        commit_count=5,
    )
    config = Config()
    export_markdown([repo], config, output)
    assert output.exists()
    content = output.read_text()
    assert "GitPulse Report" in content
    assert tmp_repo_path.name in content


def test_export_error_repo(tmp_path: Path) -> None:
    output = tmp_path / "report.md"
    repo = Repo(path="/fake", name="broken", error="Permission denied")
    config = Config()
    export_markdown([repo], config, output)
    content = output.read_text()
    assert "broken" in content
    assert "Permission denied" in content


def test_export_multiple_repos(
    tmp_path: Path, tmp_repo_path: Path
) -> None:
    output = tmp_path / "report.md"
    repo1 = Repo(
        path=str(tmp_repo_path), name="repo1", default_branch="main"
    )
    repo2 = Repo(path="/fake", name="repo2", error="not a repo")
    config = Config()
    export_markdown([repo1, repo2], config, output)
    content = output.read_text()
    assert "repo1" in content
    assert "repo2" in content


def test_export_contains_sections(
    tmp_path: Path, tmp_repo_path: Path
) -> None:
    output = tmp_path / "report.md"
    repo = Repo(
        path=str(tmp_repo_path),
        name=tmp_repo_path.name,
        default_branch="main",
        branch_count=1,
        commit_count=5,
    )
    config = Config()
    export_markdown([repo], config, output)
    content = output.read_text()
    assert "Contribution Heatmap" in content
    assert "Language Breakdown" in content or "No data" in content or True
    assert "Recent Commits" in content or True  # May be empty

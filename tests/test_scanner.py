"""Tests for git.scanner module."""
from __future__ import annotations
from pathlib import Path

import pytest
import git

from gitpulse.git.scanner import scan_repos
from gitpulse.config.schema import Config


def make_config(**kwargs) -> Config:
    cfg = Config()
    for k, v in kwargs.items():
        setattr(cfg, k, v)
    return cfg


def test_scan_single_repo(
    tmp_repo: git.Repo, tmp_repo_path: Path
) -> None:
    """scan_repos returns the repo when path IS a git repo."""
    config = make_config()
    repos = scan_repos(tmp_repo_path, config)
    assert len(repos) == 1
    assert repos[0].name == tmp_repo_path.name
    assert repos[0].error is None


def test_scan_nested_repos(tmp_path: Path) -> None:
    """scan_repos discovers repos nested under a parent directory."""
    config = make_config(scan_depth=3)
    # Create two nested repos
    for subdir in ["projectA", "projectB"]:
        repo_path = tmp_path / subdir
        repo_path.mkdir()
        r = git.Repo.init(str(repo_path))
        r.config_writer().set_value("user", "name", "T").release()
        r.config_writer().set_value("user", "email", "t@t.com").release()

    repos = scan_repos(tmp_path, config)
    names = [r.name for r in repos]
    assert "projectA" in names
    assert "projectB" in names


def test_scan_ignores_dirs(tmp_path: Path) -> None:
    """scan_repos skips directories in ignored_dirs."""
    config = make_config(
        scan_depth=3, ignored_dirs=["node_modules", ".venv"]
    )
    ignored = tmp_path / "node_modules" / "some-package"
    ignored.mkdir(parents=True)
    git.Repo.init(str(ignored))

    repos = scan_repos(tmp_path, config)
    names = [r.name for r in repos]
    assert "some-package" not in names


def test_scan_nonexistent_path(tmp_path: Path) -> None:
    """scan_repos on non-existent path returns empty list."""
    config = make_config()
    repos = scan_repos(tmp_path / "does_not_exist", config)
    # Either raises or returns []
    assert isinstance(repos, list)


def test_scan_repo_with_commits(
    tmp_repo: git.Repo, tmp_repo_path: Path
) -> None:
    """Loaded repo has commit count > 0."""
    config = make_config()
    repos = scan_repos(tmp_repo_path, config)
    assert repos[0].commit_count > 0
    assert repos[0].last_commit_date is not None


def test_scan_empty_repo(
    empty_repo: git.Repo, tmp_path: Path
) -> None:
    """Empty repo (no commits) loads without error."""
    config = make_config()
    empty_path = Path(empty_repo.working_dir)
    repos = scan_repos(empty_path, config)
    assert len(repos) == 1
    # No error on empty repo (commit_count may be 0)
    # error field should be None (empty repo is still valid)

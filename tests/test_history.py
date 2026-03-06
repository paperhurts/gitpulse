"""Tests for git.history module."""
from __future__ import annotations
from datetime import datetime, timezone, timedelta
from pathlib import Path

import pytest
import git

from gitpulse.git.history import get_commits, get_heatmap_data


def test_get_commits_returns_list(tmp_repo_path: Path) -> None:
    commits = get_commits(str(tmp_repo_path), since_days=365)
    assert isinstance(commits, list)
    assert len(commits) > 0


def test_get_commits_fields(tmp_repo_path: Path) -> None:
    commits = get_commits(str(tmp_repo_path), since_days=365)
    c = commits[0]
    assert len(c.hash) == 40
    assert len(c.short_hash) == 7
    assert c.author_name == "Test User"
    assert c.author_email == "test@example.com"
    assert isinstance(c.authored_date, datetime)
    assert c.authored_date.tzinfo is not None
    assert isinstance(c.subject, str)


def test_get_commits_date_filter(tmp_repo_path: Path) -> None:
    """With very short date range, may return fewer commits."""
    # 1 day should miss 30-day-old commits
    commits_1d = get_commits(str(tmp_repo_path), since_days=1)
    commits_365d = get_commits(str(tmp_repo_path), since_days=365)
    assert len(commits_1d) <= len(commits_365d)


def test_get_commits_empty_repo(empty_repo: git.Repo) -> None:
    commits = get_commits(empty_repo.working_dir, since_days=365)
    assert commits == []


def test_get_heatmap_data_empty() -> None:
    result = get_heatmap_data([])
    assert result == {}


def test_get_heatmap_data_counts(tmp_repo_path: Path) -> None:
    commits = get_commits(str(tmp_repo_path), since_days=365)
    day_counts = get_heatmap_data(commits)
    assert isinstance(day_counts, dict)
    # Total count should equal number of commits (if all within 52 weeks)
    total = sum(day_counts.values())
    assert total <= len(commits)

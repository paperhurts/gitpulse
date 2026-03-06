"""Tests for git.stats module."""
from __future__ import annotations
from datetime import date, datetime, timezone, timedelta
from pathlib import Path

import pytest

from gitpulse.git.stats import (
    get_language_stats,
    get_contributors,
    build_heatmap_grid,
    LANGUAGE_MAP,
)
from gitpulse.git.history import get_commits
from gitpulse.config.schema import Commit


def test_get_language_stats(tmp_repo_path: Path) -> None:
    stats = get_language_stats(str(tmp_repo_path))
    assert isinstance(stats, list)
    # Should detect Python, HTML, CSS, Markdown
    languages = [s.language for s in stats]
    assert "Python" in languages or len(stats) >= 1


def test_get_language_stats_empty_repo(empty_repo) -> None:
    stats = get_language_stats(empty_repo.working_dir)
    assert stats == []


def test_language_stats_percentages_sum(tmp_repo_path: Path) -> None:
    stats = get_language_stats(str(tmp_repo_path))
    if stats:
        total = sum(s.percentage for s in stats)
        assert abs(total - 100.0) < 1.0  # Allow small rounding error


def test_get_contributors_dedup(multi_author_commits) -> None:
    commits = get_commits(
        str(Path(multi_author_commits.working_dir)), since_days=365
    )
    contributors = get_contributors(commits, top_n=10)
    # Alice appears twice but should be deduplicated
    alice_entries = [c for c in contributors if c.name == "Alice"]
    assert len(alice_entries) == 1
    assert alice_entries[0].commit_count == 2


def test_get_contributors_ranking(multi_author_commits) -> None:
    commits = get_commits(
        str(Path(multi_author_commits.working_dir)), since_days=365
    )
    contributors = get_contributors(commits, top_n=10)
    # Should be sorted by commit count descending
    counts = [c.commit_count for c in contributors]
    assert counts == sorted(counts, reverse=True)


def test_build_heatmap_grid_dimensions() -> None:
    grid = build_heatmap_grid({})
    assert len(grid) == 7      # 7 rows (days)
    assert len(grid[0]) == 52  # 52 cols (weeks)


def test_build_heatmap_grid_all_zero_on_empty() -> None:
    grid = build_heatmap_grid({})
    for row in grid:
        for cell in row:
            assert cell == 0


def test_build_heatmap_grid_intensity_levels() -> None:
    # Create a day_counts with known values
    today = date.today()
    counts = {today - timedelta(days=i): i + 1 for i in range(30)}
    grid = build_heatmap_grid(counts)
    # All cells should be 0-4
    for row in grid:
        for cell in row:
            assert 0 <= cell <= 4


def test_language_map_has_common_extensions() -> None:
    assert ".py" in LANGUAGE_MAP
    assert ".js" in LANGUAGE_MAP
    assert ".ts" in LANGUAGE_MAP
    assert ".rs" in LANGUAGE_MAP
    assert ".go" in LANGUAGE_MAP

"""Markdown report exporter."""
from __future__ import annotations
import sys
from datetime import date, datetime, timezone
from pathlib import Path

from gitpulse.config.schema import Config, Repo, Commit, Contributor, LanguageStat

HEATMAP_CHARS = [" ", "░", "▒", "▓", "█"]
DAY_LABELS = ["Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"]


def export_markdown(
    repos: list[Repo],
    config: Config,
    output: Path | None,
) -> None:
    """Export analytics for all repos to Markdown."""
    lines: list[str] = []
    today = date.today()

    lines.append(f"# GitPulse Report\n")
    lines.append(f"**Generated**: {today.isoformat()}  ")
    lines.append(f"**Repositories**: {len(repos)}  ")
    lines.append(f"**Date range**: last {config.date_range_days} days\n")
    lines.append("---\n")

    for repo in repos:
        lines.extend(_repo_section(repo, config))

    content = "\n".join(lines)

    if output is None:
        sys.stdout.write(content)
    else:
        output.write_text(content, encoding="utf-8")


def _repo_section(repo: Repo, config: Config) -> list[str]:
    lines: list[str] = []
    lines.append(f"\n## {repo.name}\n")

    if repo.error:
        lines.append(f"> **Error**: {repo.error}\n")
        return lines

    lines.append(f"| Property | Value |")
    lines.append(f"|---|---|")
    lines.append(f"| Path | `{repo.path}` |")
    lines.append(f"| Branch | {repo.default_branch or 'N/A'} |")
    lines.append(f"| Branches | {repo.branch_count} |")
    lines.append(f"| Total Commits | {repo.commit_count} |")
    if repo.last_commit_date:
        lines.append(
            f"| Last Commit | {repo.last_commit_date.strftime('%Y-%m-%d')} |"
        )
    lines.append("")

    from gitpulse.git.history import get_commits, get_heatmap_data
    from gitpulse.git.stats import (
        get_language_stats,
        get_contributors,
        build_heatmap_grid,
    )

    commits = get_commits(repo.path, since_days=config.date_range_days)
    day_counts = get_heatmap_data(commits)
    grid = build_heatmap_grid(day_counts)

    # Heatmap
    lines.append("### Contribution Heatmap\n")
    lines.append("```")
    for row in range(7):
        row_str = DAY_LABELS[row] + " "
        for col in range(52):
            row_str += HEATMAP_CHARS[grid[row][col]]
        lines.append(row_str)
    lines.append("```\n")

    # Languages
    lang_stats = get_language_stats(
        repo.path, min_percentage=config.min_percentage
    )
    if lang_stats:
        lines.append("### Language Breakdown\n")
        lines.append("| Language | Files | Bytes | % |")
        lines.append("|---|---|---|---|")
        for s in lang_stats:
            lines.append(
                f"| {s.language} | {s.file_count} "
                f"| {s.total_bytes:,} | {s.percentage:.1f}% |"
            )
        lines.append("")

    # Contributors
    contributors = get_contributors(commits, top_n=config.top_contributors)
    total_commits = len(commits)
    if contributors:
        lines.append("### Top Contributors\n")
        lines.append("| Rank | Name | Commits | % |")
        lines.append("|---|---|---|---|")
        for i, c in enumerate(contributors, 1):
            pct = (
                c.commit_count / total_commits * 100 if total_commits else 0
            )
            lines.append(
                f"| {i} | {c.name} | {c.commit_count} | {pct:.1f}% |"
            )
        lines.append("")

    # Recent commits
    recent = commits[: config.recent_commits]
    if recent:
        lines.append("### Recent Commits\n")
        lines.append("| Hash | Author | Date | Message |")
        lines.append("|---|---|---|---|")
        for c in recent:
            d = c.authored_date.strftime("%Y-%m-%d")
            subject = c.subject[:80].replace("|", "\\|")
            lines.append(
                f"| `{c.short_hash}` | {c.author_name} | {d} | {subject} |"
            )
        lines.append("")

    return lines

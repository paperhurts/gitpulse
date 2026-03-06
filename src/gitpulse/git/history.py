"""Commit history queries."""
from __future__ import annotations
from datetime import date, datetime, timedelta, timezone

import git
import git.exc

from gitpulse.config.schema import Commit


def get_commits(
    repo_path: str,
    since_days: int = 365,
    limit: int = 10_000,
) -> list[Commit]:
    """Fetch commits from the last `since_days` days, up to `limit`."""
    since_dt = datetime.now(tz=timezone.utc) - timedelta(days=since_days)

    try:
        gr = git.Repo(repo_path)
        raw = list(gr.iter_commits(
            since=since_dt.strftime("%Y-%m-%dT%H:%M:%S"),
            max_count=limit,
        ))
    except Exception:
        return []

    result: list[Commit] = []
    for c in raw:
        try:
            msg = c.message
            if isinstance(msg, bytes):
                msg = msg.decode("utf-8", errors="replace")
            subject = msg.split("\n", 1)[0].strip()

            authored_dt = datetime.fromtimestamp(
                c.authored_date, tz=timezone.utc
            )

            result.append(Commit(
                hash=c.hexsha,
                short_hash=c.hexsha[:7],
                author_name=str(c.author.name or "Unknown"),
                author_email=str(c.author.email or ""),
                authored_date=authored_dt,
                subject=subject,
                is_merge=len(c.parents) > 1,
            ))
        except Exception:
            continue

    return result


def get_heatmap_data(commits: list[Commit]) -> dict[date, int]:
    """Aggregate commits by date for the last 52 weeks."""
    cutoff = date.today() - timedelta(weeks=52)
    counts: dict[date, int] = {}
    for c in commits:
        d = c.authored_date.date()
        if d >= cutoff:
            counts[d] = counts.get(d, 0) + 1
    return counts

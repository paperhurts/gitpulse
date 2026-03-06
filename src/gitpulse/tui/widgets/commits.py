"""Recent commits feed widget."""
from __future__ import annotations
from datetime import datetime, timezone
from textual.widget import Widget
from rich.text import Text
from gitpulse.config.schema import Commit


def _relative_time(dt: datetime) -> str:
    now = datetime.now(tz=timezone.utc)
    delta = now - dt
    secs = int(delta.total_seconds())
    if secs < 60:
        return f"{secs}s ago"
    if secs < 3600:
        return f"{secs // 60}m ago"
    if secs < 86400:
        return f"{secs // 3600}h ago"
    days = secs // 86400
    if days < 30:
        return f"{days}d ago"
    if days < 365:
        return f"{days // 30}mo ago"
    return f"{days // 365}y ago"


class CommitFeedWidget(Widget):
    """Scrollable feed of recent commits."""

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._commits: list[Commit] = []

    def render(self) -> Text:
        text = Text()
        text.append(" Recent Commits\n", style="bold")

        if not self._commits:
            text.append(" No commits in range\n", style="dim")
            return text

        width = self.size.width or 80
        subject_width = max(10, width - 42)

        for c in self._commits:
            merge_marker = "⎇ " if c.is_merge else "  "
            rel_time = _relative_time(c.authored_date)
            author = c.author_name[:14]
            subject = c.subject[:subject_width]

            text.append(f" {merge_marker}", style="")
            text.append(c.short_hash, style="yellow")
            text.append(f" {author:<14} ", style="cyan")
            text.append(f"{rel_time:>8} ", style="dim")
            text.append(subject + "\n", style="")

        return text

    def update_data(self, commits: list[Commit]) -> None:
        self._commits = commits
        self.refresh()

"""Main Textual application for GitPulse."""
from __future__ import annotations
from pathlib import Path

from textual.app import App, ComposeResult
from textual.widgets import Footer, Header, ListView, ListItem, Label, Static
from textual.containers import Horizontal, Vertical, ScrollableContainer
from textual.reactive import reactive
from textual import on

from gitpulse.config.schema import Config, Repo
from gitpulse.tui.widgets.heatmap import HeatmapWidget
from gitpulse.tui.widgets.languages import LanguageWidget
from gitpulse.tui.widgets.commits import CommitFeedWidget
from gitpulse.tui.widgets.contributors import ContributorWidget


class GitPulseApp(App):
    """Terminal dashboard for local Git repository analytics."""

    CSS_PATH = "app.tcss"
    TITLE = "GitPulse"
    BINDINGS = [
        ("q", "quit", "Quit"),
        ("r", "refresh", "Refresh"),
    ]

    selected_index: reactive[int] = reactive(0)

    def __init__(
        self,
        repos: list[Repo],
        config: Config,
        root: Path,
        **kwargs,
    ) -> None:
        super().__init__(**kwargs)
        self.repos = repos
        self.config = config
        self.root = root

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            with ScrollableContainer(id="repo-list"):
                for i, repo in enumerate(self.repos):
                    icon = "⚠ " if repo.error else ""
                    yield ListItem(
                        Label(f"{icon}{repo.name}"),
                        id=f"repo-{i}",
                    )
            with Vertical(id="right-panel"):
                yield HeatmapWidget(id="heatmap-widget")
                with Horizontal(id="h-row"):
                    yield LanguageWidget(id="lang-widget")
                    yield ContributorWidget(id="contrib-widget")
                yield CommitFeedWidget(id="commit-widget")
        yield Static(
            " [q]uit  [r]efresh  [↑↓] navigate repos",
            id="footer-bar",
        )

    def on_mount(self) -> None:
        self._load_repo_data(0)

    def on_list_item_selected(self, event) -> None:
        item_id = getattr(event.item, "id", "") or ""
        if item_id.startswith("repo-"):
            try:
                index = int(item_id.split("-", 1)[1])
                self.selected_index = index
                self._load_repo_data(index)
            except (ValueError, IndexError):
                pass

    def action_refresh(self) -> None:
        self._load_repo_data(self.selected_index)

    def on_key(self, event) -> None:
        if not self.repos:
            return
        key = event.key
        if key == "up":
            self.selected_index = max(0, self.selected_index - 1)
            self._load_repo_data(self.selected_index)
        elif key == "down":
            self.selected_index = min(
                len(self.repos) - 1, self.selected_index + 1
            )
            self._load_repo_data(self.selected_index)

    def _load_repo_data(self, index: int) -> None:
        if not self.repos:
            return
        repo = self.repos[index]
        self._highlight_repo(index)

        if repo.error:
            self._show_error(repo.error)
            return

        from gitpulse.git.history import get_commits, get_heatmap_data
        from gitpulse.git.stats import (
            get_language_stats,
            get_contributors,
            build_heatmap_grid,
        )

        commits = get_commits(
            repo.path,
            since_days=self.config.date_range_days,
        )
        day_counts = get_heatmap_data(commits)
        grid = build_heatmap_grid(day_counts)
        lang_stats = get_language_stats(
            repo.path,
            min_percentage=self.config.min_percentage,
        )
        contributors = get_contributors(
            commits,
            top_n=self.config.top_contributors,
        )
        recent = commits[: self.config.recent_commits]

        # Update widgets
        self.query_one("#heatmap-widget", HeatmapWidget).update_data(
            grid, repo.name
        )
        self.query_one("#lang-widget", LanguageWidget).update_data(
            lang_stats
        )
        self.query_one("#contrib-widget", ContributorWidget).update_data(
            contributors, len(commits)
        )
        self.query_one(
            "#commit-widget", CommitFeedWidget
        ).update_data(recent)

    def _highlight_repo(self, index: int) -> None:
        container = self.query_one("#repo-list")
        items = list(container.query(ListItem))
        for i, item in enumerate(items):
            if i == index:
                item.add_class("--highlight")
            else:
                item.remove_class("--highlight")

    def _show_error(self, message: str) -> None:
        self.query_one(
            "#heatmap-widget", HeatmapWidget
        ).update_error(message)
        self.query_one(
            "#lang-widget", LanguageWidget
        ).update_data([])
        self.query_one(
            "#contrib-widget", ContributorWidget
        ).update_data([], 0)
        self.query_one(
            "#commit-widget", CommitFeedWidget
        ).update_data([])

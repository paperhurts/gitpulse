"""Top contributors widget."""
from __future__ import annotations
from textual.widget import Widget
from rich.text import Text
from gitpulse.config.schema import Contributor


class ContributorWidget(Widget):
    """Ranked list of top contributors."""

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._contributors: list[Contributor] = []
        self._total: int = 0

    def render(self) -> Text:
        text = Text()
        text.append(" Top Contributors\n", style="bold")

        if not self._contributors:
            text.append(" No data\n", style="dim")
            return text

        for i, c in enumerate(self._contributors, 1):
            pct = (
                (c.commit_count / self._total * 100)
                if self._total
                else 0
            )
            medal = (
                ["🥇", "🥈", "🥉"][i - 1] if i <= 3 else f" {i}."
            )
            name = c.name[:18]
            text.append(f" {medal} {name:<18} ", style="")
            text.append(f"{c.commit_count:>4}", style="bold green")
            text.append(f"  {pct:.0f}%\n", style="dim")

        return text

    def update_data(
        self,
        contributors: list[Contributor],
        total: int,
    ) -> None:
        self._contributors = contributors
        self._total = total
        self.refresh()

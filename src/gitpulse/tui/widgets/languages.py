"""Language breakdown bar chart widget."""
from __future__ import annotations
from textual.widget import Widget
from rich.text import Text
from gitpulse.config.schema import LanguageStat

BAR_COLORS = [
    "#3572A5", "#f1e05a", "#e34c26", "#563d7c", "#178600",
    "#b07219", "#0075ca", "#e44b23", "#DA5B0B", "#701516",
]


class LanguageWidget(Widget):
    """Horizontal bar chart of language breakdown."""

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._stats: list[LanguageStat] = []

    def render(self) -> Text:
        text = Text()
        text.append(" Languages\n", style="bold")

        if not self._stats:
            text.append(" No data\n", style="dim")
            return text

        max_name = max(len(s.language) for s in self._stats)
        bar_width = 20

        for i, stat in enumerate(self._stats):
            color = BAR_COLORS[i % len(BAR_COLORS)]
            name = stat.language.ljust(max_name)
            filled = round(stat.percentage / 100 * bar_width)
            bar = "█" * filled + "░" * (bar_width - filled)
            pct = f"{stat.percentage:5.1f}%"
            text.append(f" {name} ", style="")
            text.append(bar, style=color)
            text.append(f" {pct}\n", style="dim")

        return text

    def update_data(self, stats: list[LanguageStat]) -> None:
        self._stats = stats
        self.refresh()

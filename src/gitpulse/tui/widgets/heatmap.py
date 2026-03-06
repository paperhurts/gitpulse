"""Heatmap widget — 52-week contribution graph."""
from __future__ import annotations
import datetime as _dt
from textual.widget import Widget
from rich.text import Text
from rich.style import Style


INTENSITY_CHARS = [" ", "░", "▒", "▓", "█"]
INTENSITY_COLORS = [
    "#2d333b",  # 0: empty
    "#0e4429",  # 1: low
    "#006d32",  # 2: medium
    "#26a641",  # 3: high
    "#39d353",  # 4: max
]
DAY_LABELS = ["Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"]


class HeatmapWidget(Widget):
    """52-week x 7-day contribution heatmap."""

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._grid: list[list[int]] = [[0] * 52 for _ in range(7)]
        self._repo_name = ""
        self._error: str | None = None

    def render(self) -> Text:
        if self._error:
            return Text(f"Error: {self._error}", style="red")

        text = Text()
        text.append(
            f" {self._repo_name} — Contribution Heatmap\n",
            style="bold",
        )

        for row in range(7):
            label = DAY_LABELS[row]
            text.append(f" {label} ", style="dim")
            for col in range(52):
                level = self._grid[row][col]
                char = INTENSITY_CHARS[level]
                color = INTENSITY_COLORS[level]
                text.append(
                    char,
                    style=Style(color=color, bgcolor=color),
                )
            text.append("\n")

        text.append("\n    ", style="")
        # Month labels approximation
        months = [
            "Jan", "Feb", "Mar", "Apr", "May", "Jun",
            "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
        ]
        today = _dt.date.today()
        month_cols: dict[int, str] = {}
        for col in range(52):
            week_offset = 51 - col
            d = today - _dt.timedelta(weeks=week_offset)
            if d.day <= 7:
                month_cols[col] = months[d.month - 1]

        label_row = [" "] * 52
        for col, mname in month_cols.items():
            if col + len(mname) <= 52:
                for i, ch in enumerate(mname):
                    label_row[col + i] = ch
        text.append("    " + "".join(label_row), style="dim")

        return text

    def update_data(
        self, grid: list[list[int]], repo_name: str
    ) -> None:
        self._grid = grid
        self._repo_name = repo_name
        self._error = None
        self.refresh()

    def update_error(self, message: str) -> None:
        self._error = message
        self.refresh()

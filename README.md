# GitPulse

A beautiful terminal dashboard for local Git repository analytics.

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

```
┌─ GitPulse ──────────────────────────────────────────────────────┐
│ ┌─ Repos ──────┐ ┌─ Heatmap ──────────────────────────────────┐ │
│ │ > my-app     │ │ Su ░░▒▒▓▓██░░░░▒▒▒░░░▓▓░░░░░░▒░░▓▓██░░░░   │ │
│ │   api-server │ │ Mo ░░░░░░░░▒▒░░░░░░░░░░▒▒░░░▒▒░░░░░░░░░░   │ │
│ │   dotfiles   │ │ Tu ░▒░░▒▒░░░░░░░▓░░░░▒▒░░░░░░░░▒▒░░░▒░░░   │ │
│ │   notes      │ │ We ░░░░░░░░░░░░▒▒░░░░░░░░░░░░░░░░▓▓░░░░░   │ │
│ │              │ │ Th ░░▒░░░▒▒░░░░░░░░░░░░░░░▒░░░░░░░░░░░░░   │ │
│ │              │ │ Fr ░░░░░░░░░░░░░░░░░░▒▒░░░░░▒░░░░░░░░░░░   │ │
│ │              │ │ Sa ░░░░░▒░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░   │ │
│ │              │ └────────────────────────────────────────────┘ │
│ │              │ ┌─ Languages ──────────┐ ┌─ Contributors ────┐ │
│ │              │ │ Python  ████████ 71% │ │ 1   alice    142  │ │
│ │              │ │ Shell   ███      18% │ │ 2   bob       89  │ │
│ │              │ │ YAML    ██       11% │ │ 3   carol     34  │ │
│ │              │ └──────────────────────┘ └───────────────────┘ │
│ │              │ ┌─ Recent Commits ───────────────────────────┐ │
│ │              │ │ abc1234 alice       2h  fix login redirect │ │
│ │              │ │ def5678 bob         5h  add rate limiting  │ │
│ │              │ │ ghi9012 alice      1d  refactor auth flow  │ │
│ └──────────────┘ └────────────────────────────────────────────┘ │
│ [q]uit  [r]efresh  [↑↓] navigate                                │
└─────────────────────────────────────────────────────────────────┘
```

## Features

- **Repository scanner** — recursively discovers all git repos under a directory
- **Contribution heatmap** — 52-week × 7-day grid, GitHub-style intensity levels
- **Language breakdown** — horizontal bar chart ranked by bytes, groups minor languages into "Other"
- **Top contributors** — ranked by commit count, deduplicated by email
- **Recent commits feed** — relative timestamps, merge commit markers
- **Markdown export** — `--export report.md` generates a full report without launching the TUI
- **Config file** — `~/.gitpulse.toml` for persistent preferences
- **Keyboard navigation** — `↑↓` to switch repos, `r` to refresh, `q` to quit

## Install

Requires Python 3.10+ and [Git](https://git-scm.com/) in your PATH.

```bash
pip install gitpulse
```

Or install from source:

```bash
git clone https://github.com/YOUR_USERNAME/gitpulse
cd gitpulse
pip install -e .
```

## Usage

```bash
# Launch TUI for current directory
gitpulse

# Scan a specific directory
gitpulse ~/projects

# Export a Markdown report (no TUI)
gitpulse --export report.md ~/projects

# Limit scan depth
gitpulse --depth 2 ~/projects

# Look back 90 days instead of the default 365
gitpulse --since 90

# Use a custom config file
gitpulse --config /path/to/config.toml
```

### Keyboard shortcuts

| Key | Action |
|-----|--------|
| `↑` / `↓` | Navigate repository list |
| `r` | Refresh data for selected repo |
| `q` | Quit |

## Configuration

GitPulse reads `~/.gitpulse.toml` on startup. All settings are optional.

```toml
[scan]
depth = 3
ignored_dirs = [".venv", "node_modules", "__pycache__", ".tox", "vendor"]

[display]
date_range_days = 365
recent_commits = 15
top_contributors = 10
heatmap_start_day = "sunday"

[languages]
min_percentage = 1.0
```

CLI flags always override config file values.

## How it works

- **Scanner**: walks the directory tree up to `scan_depth` levels, identifying git repos via `gitpython`. Skips `ignored_dirs` and hidden directories. Protects against symlink loops.
- **History**: fetches commits via `gitpython`'s `iter_commits` with a `since=` filter applied at the git level — no full-history scan.
- **Language stats**: traverses the HEAD tree (not the working directory), sums bytes per file extension, maps extensions to language names.
- **Heatmap grid**: 7 rows (Sun–Sat) × 52 columns (weeks), intensity levels 0–4 computed from quartiles of non-zero days.
- **TUI**: built with [Textual](https://textual.textualize.io/) for a proper widget lifecycle and responsive layout.

## Development

```bash
pip install -e ".[dev]"
pytest
pytest --cov=gitpulse --cov-report=term-missing
```

## License

MIT

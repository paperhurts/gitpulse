"""Language stats, contributor stats, heatmap grid builder."""
from __future__ import annotations
from collections import defaultdict
from datetime import date, timedelta

import git
import git.exc

from gitpulse.config.schema import Commit, Contributor, LanguageStat


LANGUAGE_MAP: dict[str, str] = {
    ".py": "Python", ".pyw": "Python",
    ".js": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
    ".ts": "TypeScript", ".mts": "TypeScript",
    ".jsx": "JavaScript", ".tsx": "TypeScript",
    ".rs": "Rust", ".go": "Go",
    ".java": "Java", ".kt": "Kotlin", ".kts": "Kotlin",
    ".scala": "Scala", ".cs": "C#",
    ".c": "C", ".h": "C/C++", ".cpp": "C++", ".cxx": "C++",
    ".cc": "C++", ".hpp": "C++",
    ".rb": "Ruby", ".php": "PHP",
    ".swift": "Swift", ".m": "Objective-C",
    ".sh": "Shell", ".bash": "Shell", ".zsh": "Shell", ".fish": "Shell",
    ".html": "HTML", ".htm": "HTML",
    ".css": "CSS", ".scss": "CSS", ".sass": "CSS", ".less": "CSS",
    ".json": "JSON", ".yaml": "YAML", ".yml": "YAML",
    ".toml": "TOML", ".md": "Markdown", ".rst": "reStructuredText",
    ".sql": "SQL", ".r": "R", ".lua": "Lua",
    ".ex": "Elixir", ".exs": "Elixir",
    ".hs": "Haskell", ".dart": "Dart",
    ".vue": "Vue", ".svelte": "Svelte",
    ".tf": "Terraform", ".hcl": "HCL",
    ".dockerfile": "Docker", ".xml": "XML",
}

BINARY_EXTENSIONS: frozenset[str] = frozenset({
    ".png", ".jpg", ".jpeg", ".gif", ".ico", ".svg", ".webp", ".bmp",
    ".pdf", ".zip", ".tar", ".gz", ".bz2", ".xz", ".7z", ".rar",
    ".whl", ".pyc", ".pyo", ".exe", ".dll", ".so", ".dylib",
    ".class", ".jar", ".war", ".ear",
    ".mp3", ".mp4", ".avi", ".mov", ".mkv", ".wav", ".flac",
    ".ttf", ".otf", ".woff", ".woff2", ".eot",
    ".db", ".sqlite", ".sqlite3",
})


def get_language_stats(
    repo_path: str,
    min_percentage: float = 1.0,
) -> list[LanguageStat]:
    """Get language breakdown from HEAD tree (bytes metric)."""
    try:
        gr = git.Repo(repo_path)
        tree = gr.head.commit.tree
    except Exception:
        return []

    ext_bytes: dict[str, int] = defaultdict(int)
    ext_files: dict[str, int] = defaultdict(int)

    for blob in tree.traverse():
        if blob.type != "blob":
            continue
        name = blob.name.lower()
        dot = name.rfind(".")
        ext = name[dot:] if dot != -1 else ""

        if ext in BINARY_EXTENSIONS:
            continue
        if not ext:
            continue

        size = blob.size
        ext_bytes[ext] += size
        ext_files[ext] += 1

    total_bytes = sum(ext_bytes.values())
    if total_bytes == 0:
        return []

    # Map extensions to languages
    lang_bytes: dict[str, int] = defaultdict(int)
    lang_files: dict[str, int] = defaultdict(int)
    lang_ext: dict[str, str] = {}

    for ext, nbytes in ext_bytes.items():
        lang = LANGUAGE_MAP.get(
            ext, ext.lstrip(".").upper() or "Other"
        )
        lang_bytes[lang] += nbytes
        lang_files[lang] += ext_files[ext]
        if lang not in lang_ext:
            lang_ext[lang] = ext

    # Compute percentages, bucket small languages into Other
    stats: list[LanguageStat] = []
    other_bytes = 0
    other_files = 0

    for lang, nbytes in sorted(
        lang_bytes.items(), key=lambda x: -x[1]
    ):
        pct = nbytes / total_bytes * 100
        if pct < min_percentage:
            other_bytes += nbytes
            other_files += lang_files[lang]
        else:
            stats.append(LanguageStat(
                extension=lang_ext.get(lang, ""),
                language=lang,
                file_count=lang_files[lang],
                total_bytes=nbytes,
                percentage=pct,
            ))

    if other_bytes > 0:
        stats.append(LanguageStat(
            extension="",
            language="Other",
            file_count=other_files,
            total_bytes=other_bytes,
            percentage=other_bytes / total_bytes * 100,
        ))

    return stats


def get_contributors(
    commits: list[Commit],
    top_n: int = 10,
) -> list[Contributor]:
    """Get top contributors ranked by commit count, deduped by email."""
    if not commits:
        return []

    # Group by email (fallback to name for empty email)
    by_email: dict[str, list[Commit]] = defaultdict(list)
    for c in commits:
        key = c.author_email.strip() or f"name:{c.author_name}"
        by_email[key].append(c)

    contributors: list[Contributor] = []
    for email_key, cs in by_email.items():
        latest = max(cs, key=lambda c: c.authored_date)
        earliest = min(cs, key=lambda c: c.authored_date)
        contributors.append(Contributor(
            name=latest.author_name,
            email=latest.author_email,
            commit_count=len(cs),
            first_commit=earliest.authored_date,
            last_commit=latest.authored_date,
        ))

    return sorted(
        contributors, key=lambda c: -c.commit_count
    )[:top_n]


def build_heatmap_grid(
    day_counts: dict[date, int],
) -> list[list[int]]:
    """
    Build a 7-row x 52-col grid of intensity levels (0-4).
    Rows: Sun(0) Mon(1) ... Sat(6)
    Cols: week 0 = 52 weeks ago, col 51 = current week
    """
    today = date.today()

    # Build 52 weeks of dates
    # grid[row][col]: row=day_of_week(0=Sun), col=week(0=oldest)
    grid = [[0] * 52 for _ in range(7)]

    # Determine intensity thresholds from non-zero days
    non_zero = [v for v in day_counts.values() if v > 0]
    if non_zero:
        non_zero_sorted = sorted(non_zero)
        n = len(non_zero_sorted)
        q1 = non_zero_sorted[n // 4]
        q2 = non_zero_sorted[n // 2]
        q3 = non_zero_sorted[3 * n // 4]
    else:
        q1 = q2 = q3 = 1

    def intensity(count: int) -> int:
        if count == 0:
            return 0
        if count <= q1:
            return 1
        if count <= q2:
            return 2
        if count <= q3:
            return 3
        return 4

    # Fill grid: most-recent week is col 51
    # last_saturday anchors the right edge of the grid
    last_saturday = today + timedelta(days=(5 - today.weekday()) % 7)

    for col in range(52):
        # col=51 is current week, col=0 is 51 weeks ago
        week_offset = 51 - col
        week_start = last_saturday - timedelta(
            weeks=week_offset, days=6
        )
        for row in range(7):
            d = week_start + timedelta(days=row)
            count = day_counts.get(d, 0)
            grid[row][col] = intensity(count)

    return grid

"""Data models and configuration schema for GitPulse."""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Repo:
    path: str
    name: str
    is_bare: bool = False
    default_branch: str | None = None
    branch_count: int = 0
    commit_count: int = 0
    last_commit_date: datetime | None = None
    error: str | None = None


@dataclass
class Commit:
    hash: str
    short_hash: str
    author_name: str
    author_email: str
    authored_date: datetime
    subject: str
    is_merge: bool = False


@dataclass
class Contributor:
    name: str
    email: str
    commit_count: int
    first_commit: datetime
    last_commit: datetime


@dataclass
class LanguageStat:
    extension: str
    language: str
    file_count: int
    total_bytes: int
    percentage: float


@dataclass
class Config:
    scan_depth: int = 3
    ignored_dirs: list[str] = field(
        default_factory=lambda: [
            ".venv", "node_modules", "__pycache__", ".tox", "vendor",
            "dist", "build", ".mypy_cache", ".pytest_cache",
        ]
    )
    date_range_days: int = 365
    recent_commits: int = 15
    top_contributors: int = 10
    heatmap_start_day: str = "sunday"
    min_percentage: float = 1.0

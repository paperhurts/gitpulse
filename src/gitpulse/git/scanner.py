"""Repository scanner — discovers git repos under a directory."""
from __future__ import annotations
import os
from pathlib import Path
from datetime import datetime, timezone

import git
import git.exc

from gitpulse.config.schema import Config, Repo


def scan_repos(directory: Path, config: Config) -> list[Repo]:
    """Discover all git repos under directory, respecting config limits."""
    directory = directory.resolve()

    # Check if directory itself is a git repo
    if _is_git_repo(directory):
        return [_load_repo(directory)]

    repos: list[Repo] = []
    seen_real_paths: set[str] = set()

    _walk_for_repos(
        directory,
        depth=0,
        max_depth=config.scan_depth,
        ignored=set(config.ignored_dirs),
        repos=repos,
        seen=seen_real_paths,
    )

    return sorted(repos, key=lambda r: r.name.lower())


def _is_git_repo(path: Path) -> bool:
    try:
        git.Repo(str(path))
        return True
    except Exception:
        return False


def _walk_for_repos(
    directory: Path,
    depth: int,
    max_depth: int,
    ignored: set[str],
    repos: list[Repo],
    seen: set[str],
) -> None:
    if depth > max_depth:
        return

    try:
        entries = list(os.scandir(directory))
    except (PermissionError, FileNotFoundError, OSError):
        return

    for entry in entries:
        if not entry.is_dir(follow_symlinks=True):
            continue
        if entry.name in ignored or entry.name.startswith('.'):
            continue

        subdir = Path(entry.path)
        try:
            real = str(subdir.resolve())
        except Exception:
            continue

        if real in seen:
            continue
        seen.add(real)

        if _is_git_repo(subdir):
            repos.append(_load_repo(subdir))
        else:
            _walk_for_repos(
                subdir,
                depth + 1,
                max_depth,
                ignored,
                repos,
                seen,
            )


def _load_repo(path: Path) -> Repo:
    """Load a single Repo from a git repository path."""
    name = path.name
    try:
        gr = git.Repo(str(path))
        is_bare = gr.bare

        # Default branch
        default_branch: str | None = None
        try:
            default_branch = gr.active_branch.name
        except TypeError:
            # Detached HEAD
            try:
                default_branch = gr.head.ref.name
            except Exception:
                default_branch = None

        # Branch count
        branch_count = len(list(gr.branches))

        # Commit stats (just count from HEAD, limited for speed)
        commit_count = 0
        last_commit_date: datetime | None = None
        try:
            commits = list(gr.iter_commits(max_count=10000))
            commit_count = len(commits)
            if commits:
                ts = commits[0].authored_date
                last_commit_date = datetime.fromtimestamp(
                    ts, tz=timezone.utc
                )
        except Exception:
            pass

        return Repo(
            path=str(path),
            name=name,
            is_bare=is_bare,
            default_branch=default_branch,
            branch_count=branch_count,
            commit_count=commit_count,
            last_commit_date=last_commit_date,
        )

    except git.exc.InvalidGitRepositoryError as exc:
        return Repo(
            path=str(path), name=name, error=f"Invalid repo: {exc}"
        )
    except git.exc.NoSuchPathError as exc:
        return Repo(
            path=str(path), name=name, error=f"Path not found: {exc}"
        )
    except PermissionError as exc:
        return Repo(
            path=str(path), name=name, error=f"Permission denied: {exc}"
        )
    except Exception as exc:
        return Repo(path=str(path), name=name, error=str(exc))

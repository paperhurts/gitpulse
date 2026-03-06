"""Shared fixtures for GitPulse tests."""
from __future__ import annotations
from datetime import datetime, timezone, timedelta
from pathlib import Path

import pytest
import git


@pytest.fixture
def tmp_repo(tmp_path: Path) -> git.Repo:
    """Create a temporary git repository with sample commits."""
    repo = git.Repo.init(str(tmp_path))

    # Configure author
    repo.config_writer().set_value("user", "name", "Test User").release()
    repo.config_writer().set_value(
        "user", "email", "test@example.com"
    ).release()

    # Create some files and commits
    files = {
        "main.py": "# Python file\nprint('hello')\n",
        "utils.py": "# Utilities\ndef helper():\n    pass\n",
        "index.html": "<html><body>Hello</body></html>\n",
        "styles.css": "body { margin: 0; }\n",
        "README.md": "# Test Repo\nA test repository.\n",
    }
    for fname, content in files.items():
        fpath = tmp_path / fname
        fpath.write_text(content)
        repo.index.add([fname])

    # Make multiple commits on different days
    base_time = datetime.now(tz=timezone.utc) - timedelta(days=30)
    for i in range(5):
        commit_time = base_time + timedelta(days=i * 5)
        git_date = commit_time.strftime("%Y-%m-%d %H:%M:%S +0000")
        repo.index.commit(
            f"commit {i + 1}: add files",
            author_date=git_date,
            commit_date=git_date,
        )

    return repo


@pytest.fixture
def tmp_repo_path(tmp_repo: git.Repo) -> Path:
    """Return the path to the temporary repo as a Path."""
    return Path(tmp_repo.working_dir)


@pytest.fixture
def empty_repo(tmp_path: Path) -> git.Repo:
    """Create a git repo with no commits."""
    repo = git.Repo.init(str(tmp_path / "empty"))
    repo.config_writer().set_value("user", "name", "Alice").release()
    repo.config_writer().set_value(
        "user", "email", "alice@example.com"
    ).release()
    return repo


@pytest.fixture
def multi_author_commits(tmp_path: Path) -> git.Repo:
    """Repo with commits from multiple authors."""
    repo = git.Repo.init(str(tmp_path))
    repo.config_writer().set_value("user", "name", "Alice").release()
    repo.config_writer().set_value(
        "user", "email", "alice@example.com"
    ).release()

    authors = [
        ("Alice", "alice@example.com"),
        ("Bob", "bob@example.com"),
        ("Alice", "alice@example.com"),  # Same author again
        ("Charlie", "charlie@example.com"),
    ]

    base_time = datetime.now(tz=timezone.utc) - timedelta(days=10)
    for i, (name, email) in enumerate(authors):
        fpath = tmp_path / f"file{i}.py"
        fpath.write_text(f"# file {i}\n")
        repo.index.add([f"file{i}.py"])
        commit_time = base_time + timedelta(days=i)
        git_date = commit_time.strftime("%Y-%m-%d %H:%M:%S +0000")
        from git import Actor
        author = Actor(name, email)
        repo.index.commit(
            f"commit by {name}",
            author=author,
            committer=author,
            author_date=git_date,
            commit_date=git_date,
        )

    return repo

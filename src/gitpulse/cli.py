"""Click CLI entry point for GitPulse."""
from __future__ import annotations
import sys
from pathlib import Path

import click

from gitpulse import __version__
from gitpulse.config.loader import load_config


@click.command()
@click.argument("directory", default=".", type=click.Path(exists=False))
@click.option("--export", "export_path", default=None, metavar="PATH",
              help="Export Markdown report to PATH (skip TUI)")
@click.option("--depth", default=None, type=int,
              help="Max directory depth for repo discovery")
@click.option("--since", default=None, type=int, metavar="DAYS",
              help="Look back N days (overrides config date_range_days)")
@click.option("--config", "config_path", default=None,
              type=click.Path(exists=False),
              help="Path to config file [default: ~/.gitpulse.toml]")
@click.option("--no-config", is_flag=True, default=False,
              help="Ignore config file, use built-in defaults")
@click.version_option(__version__, prog_name="gitpulse")
def cli(
    directory: str,
    export_path: str | None,
    depth: int | None,
    since: int | None,
    config_path: str | None,
    no_config: bool,
) -> None:
    """GitPulse — terminal dashboard for local Git repository analytics.

    Scans DIRECTORY (default: current dir) for Git repositories and
    displays an interactive analytics dashboard.
    """
    dir_path = Path(directory).resolve()
    if not dir_path.exists():
        click.echo(f"Error: directory not found: {directory}", err=True)
        sys.exit(1)

    cfg_path = None if no_config else (
        Path(config_path) if config_path else None
    )
    config = load_config(
        config_path=cfg_path if not no_config else Path("/dev/null"),
        scan_depth=depth,
        date_range_days=since,
    )

    if export_path:
        _run_export(dir_path, export_path, config)
    else:
        _run_tui(dir_path, config)


def _run_tui(directory: Path, config) -> None:
    from gitpulse.git.scanner import scan_repos
    from gitpulse.tui.app import GitPulseApp

    repos = scan_repos(directory, config)
    if not repos:
        click.echo(
            f"No Git repositories found under {directory}", err=True
        )
        sys.exit(1)

    app = GitPulseApp(repos=repos, config=config, root=directory)
    app.run()


def _run_export(directory: Path, export_path: str, config) -> None:
    from gitpulse.git.scanner import scan_repos
    from gitpulse.export.markdown import export_markdown

    repos = scan_repos(directory, config)
    if not repos:
        click.echo(
            f"No Git repositories found under {directory}", err=True
        )
        sys.exit(1)

    out = Path(export_path) if export_path != "-" else None
    export_markdown(repos, config, out)
    if out:
        click.echo(f"Report written to {out}")

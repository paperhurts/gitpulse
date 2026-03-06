"""Tests for config loading."""
from __future__ import annotations
from pathlib import Path

import pytest

from gitpulse.config.schema import Config
from gitpulse.config.loader import load_config


def test_load_config_defaults() -> None:
    cfg = load_config(config_path=Path("/nonexistent/path.toml"))
    assert isinstance(cfg, Config)
    assert cfg.scan_depth == 3
    assert cfg.date_range_days == 365
    assert cfg.recent_commits == 15


def test_load_config_from_toml(tmp_path: Path) -> None:
    toml_content = """
[scan]
depth = 5

[display]
date_range_days = 180
recent_commits = 20
"""
    config_file = tmp_path / "config.toml"
    config_file.write_text(toml_content)

    try:
        cfg = load_config(config_path=config_file)
        assert cfg.scan_depth == 5
        assert cfg.date_range_days == 180
        assert cfg.recent_commits == 20
    except ImportError:
        pytest.skip("tomli not installed")


def test_load_config_malformed_toml(tmp_path: Path) -> None:
    """Malformed TOML falls back to defaults without crashing."""
    config_file = tmp_path / "bad.toml"
    config_file.write_text("this is not valid toml }{][")

    try:
        cfg = load_config(config_path=config_file)
        # Should use defaults
        assert cfg.scan_depth == 3
    except ImportError:
        pytest.skip("tomli not installed")


def test_load_config_cli_overrides() -> None:
    cfg = load_config(
        config_path=Path("/nonexistent.toml"),
        scan_depth=7,
        date_range_days=90,
    )
    assert cfg.scan_depth == 7
    assert cfg.date_range_days == 90


def test_load_config_none_overrides_ignored() -> None:
    """None CLI values should not override TOML/defaults."""
    cfg = load_config(
        config_path=Path("/nonexistent.toml"),
        scan_depth=None,
    )
    assert cfg.scan_depth == 3  # Default preserved

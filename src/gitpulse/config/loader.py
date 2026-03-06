"""Config loader — merges TOML file with CLI overrides."""
from __future__ import annotations
import sys
import warnings
from pathlib import Path
from gitpulse.config.schema import Config

if sys.version_info >= (3, 11):
    import tomllib
else:
    try:
        import tomli as tomllib
    except ImportError:
        tomllib = None  # type: ignore[assignment]


DEFAULT_CONFIG_PATH = Path.home() / ".gitpulse.toml"


def load_config(
    config_path: Path | None = None,
    **cli_overrides: object,
) -> Config:
    """Load config from TOML file then apply CLI overrides."""
    cfg = Config()
    path = config_path or DEFAULT_CONFIG_PATH

    if path.exists():
        if tomllib is None:
            warnings.warn(
                "tomli package not installed; cannot parse config file. "
                "Install with: pip install tomli",
                stacklevel=2,
            )
        else:
            try:
                data = tomllib.loads(path.read_text(encoding="utf-8"))
                _merge_toml(cfg, data)
            except Exception as exc:  # noqa: BLE001
                import sys as _sys
                print(
                    f"Warning: could not parse {path}: {exc}",
                    file=_sys.stderr,
                )

    # Apply CLI overrides (skip None values)
    for key, value in cli_overrides.items():
        if value is not None and hasattr(cfg, key):
            setattr(cfg, key, value)

    return cfg


def _merge_toml(cfg: Config, data: dict) -> None:
    scan = data.get("scan", {})
    if "depth" in scan:
        cfg.scan_depth = int(scan["depth"])
    if "ignored_dirs" in scan:
        cfg.ignored_dirs = list(scan["ignored_dirs"])

    display = data.get("display", {})
    if "date_range_days" in display:
        cfg.date_range_days = int(display["date_range_days"])
    if "recent_commits" in display:
        cfg.recent_commits = int(display["recent_commits"])
    if "top_contributors" in display:
        cfg.top_contributors = int(display["top_contributors"])
    if "heatmap_start_day" in display:
        cfg.heatmap_start_day = str(display["heatmap_start_day"]).lower()

    languages = data.get("languages", {})
    if "min_percentage" in languages:
        cfg.min_percentage = float(languages["min_percentage"])

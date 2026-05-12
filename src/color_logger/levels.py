"""Level registry and per-level config.

Each level is a `LevelConfig`. The default registry is loaded from
`data/levels.json` at module-load time and mirrors LEVELS.md.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from importlib.resources import files


@dataclass(frozen=True)
class LevelConfig:
    """Per-level behavior — see LEVELS.md for intent."""

    name: str
    show_timestamp_console: bool = False
    show_timestamp_file: bool = True
    show_tag: bool = True
    prefix: str | None = None  # None → f"[{name.upper()}]"
    track_source: bool = False
    include_traceback: bool = False
    transform: str | None = None  # "upper" → uppercase whole message (dalek EXPLAIN)
    emoji: str = ""

    def display_prefix(self) -> str:
        if not self.show_tag:
            return ""
        return self.prefix if self.prefix is not None else f"[{self.name.upper()}]"


def _load_default_levels() -> dict[str, LevelConfig]:
    raw = json.loads(
        files("color_logger.data").joinpath("levels.json").read_text(encoding="utf-8")
    )
    return {entry["name"]: LevelConfig(**entry) for entry in raw}


# Module-level registry. Mutating this affects all loggers in the process.
LEVELS: dict[str, LevelConfig] = _load_default_levels()


def get_level(name: str) -> LevelConfig:
    """Look up a level by name (case-insensitive). Falls back to `info`."""
    key = name.lower()
    if key in LEVELS:
        return LEVELS[key]
    return LEVELS["info"]


def all_level_names() -> list[str]:
    return list(LEVELS.keys())

"""Theme loader. Themes map level names → {forecolor, backcolor} (color names)."""
from __future__ import annotations

import json
from importlib.resources import files
from pathlib import Path

from color_logger.colors import back, fore


def load_theme(name_or_path: str) -> dict[str, dict[str, str]]:
    """Load a theme by bundled name or absolute file path.

    Returns a dict like `{"info": {"fg": "<ansi>", "bg": "<ansi>"}, ...}` —
    color names already resolved to ANSI codes.
    """
    if Path(name_or_path).is_absolute() or name_or_path.endswith(".json"):
        raw = json.loads(Path(name_or_path).read_text(encoding="utf-8"))
    else:
        raw = json.loads(
            files("color_logger.data.themes")
            .joinpath(f"{name_or_path}.json")
            .read_text(encoding="utf-8")
        )

    resolved: dict[str, dict[str, str]] = {}
    for level, slots in raw.items():
        if level == "theme_name":
            continue
        if not isinstance(slots, dict):
            continue
        resolved[level] = {
            "fg": fore(slots.get("forecolor", "")),
            "bg": back(slots.get("backcolor", "")),
        }
    return resolved


def available_themes() -> list[str]:
    return sorted(
        p.stem
        for p in files("color_logger.data.themes").iterdir()
        if p.name.endswith(".json")
    )

"""Mode registry — which levels are visible on console under each mode.

File output is always all-levels regardless of mode (see writer.py).
"""
from __future__ import annotations

import json
from importlib.resources import files


def _load_default_modes() -> dict[str, list[str]]:
    return json.loads(
        files("color_logger.data").joinpath("modes.json").read_text(encoding="utf-8")
    )


# Output modes: mutually exclusive console-visibility filters.
MODES: dict[str, list[str]] = _load_default_modes()

# Execution modes: orthogonal flags that stack on top of an output mode.
EXECUTION_MODES: set[str] = {"dalek", "toast", "sassy", "dev"}


def visible_levels(output_mode: str, execution_modes: set[str] | None = None) -> set[str]:
    """Return the set of level names that should print to console."""
    base = set(MODES.get(output_mode, MODES["normal"]))
    execs = execution_modes or set()
    if "dalek" in execs:
        base.add("explain")
    if "sassy" in execs:
        base.add("sarcasm")
    if "toast" in execs:
        base.add("toast")
    return base


def all_mode_names() -> list[str]:
    return list(MODES.keys())

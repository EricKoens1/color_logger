"""Tests for theme loader."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from color_logger.themes import available_themes, load_theme


def test_default_theme_loads() -> None:
    theme = load_theme("default")
    assert "info" in theme
    assert "fg" in theme["info"]
    assert "bg" in theme["info"]
    # info defaults to cyan in default theme — should resolve to ANSI 36
    assert theme["info"]["fg"] == "\033[36m"


def test_all_bundled_themes_load() -> None:
    for name in available_themes():
        theme = load_theme(name)
        # Every theme should at least have info/error keys.
        assert "info" in theme
        assert "error" in theme


def test_theme_from_absolute_path(tmp_path: Path) -> None:
    custom = tmp_path / "custom.json"
    custom.write_text(json.dumps({
        "theme_name": "Custom",
        "info": {"forecolor": "magenta", "backcolor": "yellow"},
    }))
    theme = load_theme(str(custom))
    assert theme["info"]["fg"] == "\033[35m"  # magenta
    assert theme["info"]["bg"] == "\033[43m"  # yellow bg


def test_theme_name_is_skipped() -> None:
    """The 'theme_name' meta key should not appear as a level entry."""
    theme = load_theme("default")
    assert "theme_name" not in theme


def test_unknown_theme_raises() -> None:
    with pytest.raises(FileNotFoundError):
        load_theme("does-not-exist")

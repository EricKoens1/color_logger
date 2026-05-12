"""Tests for the level registry."""
from __future__ import annotations

from color_logger.levels import LEVELS, all_level_names, get_level


def test_default_levels_loaded() -> None:
    names = all_level_names()
    # Spec calls for 25-26 levels (LEVELS.md). We loaded 26.
    assert "info" in names
    assert "debug" in names
    assert "explain" in names
    assert "toast" in names
    assert "sarcasm" in names
    assert len(names) >= 25


def test_get_level_case_insensitive() -> None:
    assert get_level("INFO").name == "info"
    assert get_level("Debug").name == "debug"
    assert get_level("eXpLaIn").name == "explain"


def test_get_level_unknown_falls_back_to_info() -> None:
    assert get_level("nonsense").name == "info"


def test_info_no_console_timestamp() -> None:
    assert LEVELS["info"].show_timestamp_console is False
    assert LEVELS["info"].show_timestamp_file is True


def test_debug_has_console_timestamp_and_track() -> None:
    cfg = LEVELS["debug"]
    assert cfg.show_timestamp_console is True
    assert cfg.track_source is True


def test_error_has_traceback() -> None:
    assert LEVELS["error"].include_traceback is True
    assert LEVELS["fatal"].include_traceback is True
    assert LEVELS["critical"].include_traceback is True


def test_explain_uppercase_transform() -> None:
    assert LEVELS["explain"].transform == "upper"


def test_ui_menu_no_tag() -> None:
    """UI/menu/whisper/info output should not be prefixed with [LEVEL]."""
    assert LEVELS["info"].show_tag is False
    assert LEVELS["ui"].show_tag is False
    assert LEVELS["menu"].show_tag is False
    assert LEVELS["whisper"].show_tag is False


def test_display_prefix() -> None:
    assert LEVELS["info"].display_prefix() == ""
    assert LEVELS["ui"].display_prefix() == ""
    assert LEVELS["success"].display_prefix() == "[SUCCESS]"

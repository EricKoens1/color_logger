"""Tests for mode → visible-levels mapping."""
from __future__ import annotations

from color_logger.modes import all_mode_names, visible_levels


def test_normal_excludes_debug() -> None:
    visible = visible_levels("normal")
    assert "debug" not in visible
    assert "info" in visible
    assert "error" in visible


def test_normal_excludes_diagnostic_lifecycle_levels() -> None:
    """startup, shutdown, database are diagnostic in normal mode (file-log only).

    Visible again under --debug / --verbose. Reasoning: in interactive CLIs the
    user's visible "starting / done / connected to DB" messaging is carried by
    `success` / `ui` text; these levels just clutter normal-mode console.
    """
    visible = visible_levels("normal")
    assert "startup" not in visible
    assert "shutdown" not in visible
    assert "database" not in visible


def test_debug_includes_debug() -> None:
    visible = visible_levels("debug")
    assert "debug" in visible
    assert "tracking" in visible


def test_silent_only_errors() -> None:
    visible = visible_levels("silent")
    assert visible == {"error", "critical", "fatal"}


def test_quiet_excludes_debug_and_success() -> None:
    visible = visible_levels("quiet")
    assert "debug" not in visible
    assert "success" not in visible
    assert "info" in visible
    assert "error" in visible


def test_dalek_execution_unlocks_explain() -> None:
    base = visible_levels("normal")
    with_dalek = visible_levels("normal", execution_modes={"dalek"})
    assert "explain" not in base
    assert "explain" in with_dalek


def test_sassy_execution_unlocks_sarcasm() -> None:
    with_sassy = visible_levels("normal", execution_modes={"sassy"})
    assert "sarcasm" in with_sassy


def test_unknown_mode_falls_back_to_normal() -> None:
    assert visible_levels("nonsense") == visible_levels("normal")


def test_all_modes_listed() -> None:
    names = all_mode_names()
    for required in ["normal", "debug", "verbose", "quiet", "silent", "performance", "tracking", "secure"]:
        assert required in names

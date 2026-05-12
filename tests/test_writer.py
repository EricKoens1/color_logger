"""Tests for the writer (formatting + console/file split)."""
from __future__ import annotations

import io
import os
from pathlib import Path

import pytest

from color_logger.logger import ColorLogger


def _capture_logger(tmp_path: Path, **kwargs) -> tuple[ColorLogger, io.StringIO]:
    """Build a logger that writes console output into a StringIO."""
    logger = ColorLogger(log_dir=str(tmp_path), app_name="test", retention=None, **kwargs)
    buf = io.StringIO()
    logger._console_stream = buf
    logger._use_colors = False  # easier assertions without ANSI noise
    return logger, buf


def test_info_no_console_timestamp(tmp_path: Path) -> None:
    logger, buf = _capture_logger(tmp_path)
    logger.log("hello", "info")
    out = buf.getvalue()
    assert "hello" in out
    # The timestamp pattern [YYYY-MM-DD ...] should NOT be in console output for info
    assert not out.startswith("[2")


def test_debug_has_console_timestamp(tmp_path: Path) -> None:
    logger, buf = _capture_logger(tmp_path, mode="debug")
    logger.log("debug message", "debug")
    out = buf.getvalue()
    assert "debug message" in out
    assert "[20" in out  # timestamp present


def test_file_always_has_timestamp(tmp_path: Path) -> None:
    """Even for INFO (no console timestamp), the file gets one."""
    logger, _ = _capture_logger(tmp_path)
    logger.log("hello", "info")
    logger.close()
    file_text = Path(logger.log_file_path).read_text()
    assert "[20" in file_text  # timestamp present in file
    assert "hello" in file_text


def test_quiet_mode_filters_console_but_not_file(tmp_path: Path) -> None:
    logger, buf = _capture_logger(tmp_path, mode="quiet")
    logger.log("debug detail", "debug")  # not in quiet's visible set
    logger.log("important", "error")
    logger.close()

    console = buf.getvalue()
    assert "debug detail" not in console
    assert "important" in console

    file_text = Path(logger.log_file_path).read_text()
    # File records EVERYTHING regardless of mode.
    assert "debug detail" in file_text
    assert "important" in file_text


def test_no_color_strips_ansi(tmp_path: Path) -> None:
    logger = ColorLogger(log_dir=str(tmp_path), app_name="test", retention=None, force_no_color=True)
    buf = io.StringIO()
    logger._console_stream = buf
    logger._use_colors = False
    logger.log("plain", "info")
    assert "\033[" not in buf.getvalue()


def test_no_color_env(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Setting NO_COLOR env var disables colors even on a TTY."""
    monkeypatch.setenv("NO_COLOR", "1")
    logger = ColorLogger(log_dir=str(tmp_path), app_name="test", retention=None)
    assert logger._use_colors is False


def test_ui_level_no_tag(tmp_path: Path) -> None:
    """UI level should not have [UI] prefix."""
    logger, buf = _capture_logger(tmp_path)
    logger.log("--- Section Header ---", "ui")
    out = buf.getvalue()
    assert "[UI]" not in out
    assert "--- Section Header ---" in out


def test_explain_uppercases_message(tmp_path: Path) -> None:
    logger, buf = _capture_logger(tmp_path, mode="normal", execution_modes={"dalek"})
    # Need to bypass the dalek pause prompt
    import builtins
    original_input = builtins.input
    builtins.input = lambda *a, **k: ""
    try:
        logger.log("loading data", "explain")
    finally:
        builtins.input = original_input
    out = buf.getvalue()
    assert "LOADING DATA" in out


def test_traceback_appended_on_error(tmp_path: Path) -> None:
    logger, buf = _capture_logger(tmp_path)
    try:
        1 / 0
    except ZeroDivisionError as exc:
        logger.log("math broke", "error", exception=exc)
    assert "ZeroDivisionError" in buf.getvalue()


def test_track_source_points_at_caller(tmp_path: Path) -> None:
    logger, buf = _capture_logger(tmp_path, mode="debug")
    logger.log("trace me", "debug")  # this line
    out = buf.getvalue()
    assert "test_writer.py" in out
    assert "Func: test_track_source_points_at_caller" in out


def test_close_is_idempotent(tmp_path: Path) -> None:
    logger, _ = _capture_logger(tmp_path)
    logger.close()
    logger.close()  # should not raise


def test_set_mode_changes_visibility(tmp_path: Path) -> None:
    logger, buf = _capture_logger(tmp_path, mode="normal")
    logger.log("not visible", "debug")
    assert "not visible" not in buf.getvalue()

    logger.set_mode("debug")
    logger.log("now visible", "debug")
    assert "now visible" in buf.getvalue()


def test_console_false_writes_file_only(tmp_path: Path) -> None:
    """`_console=False` suppresses console output but file still gets it.

    This is the path used by `log_input` so the typed response — already
    echoed by terminal line discipline — does not double on console.
    """
    logger, buf = _capture_logger(tmp_path)
    logger.log("user typed: hello", "input", _console=False)
    logger.close()

    assert buf.getvalue() == ""  # nothing on console
    file_text = Path(logger.log_file_path).read_text()
    assert "user typed: hello" in file_text  # but file got it

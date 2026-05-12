"""Tests for the module-level proxy API."""
from __future__ import annotations

import io
import sys

import pytest

import color_logger as cl
from color_logger import api


@pytest.fixture(autouse=True)
def reset_default():
    """Reset the module-level default logger between tests."""
    api._default = None
    api._warned_uninit = False
    yield
    api.shutdown()
    api._warned_uninit = False


def test_init_returns_a_logger() -> None:
    logger = cl.init(mode="debug", theme="default")
    assert logger is not None
    assert logger.mode == "debug"


def test_log_without_init_warns_once(capsys: pytest.CaptureFixture[str]) -> None:
    cl.log("first call", "info")
    captured = capsys.readouterr()
    assert "WARNING" in captured.err

    # Second call should not re-warn.
    cl.log("second call", "info")
    captured2 = capsys.readouterr()
    assert "WARNING" not in captured2.err


def test_set_mode_proxy() -> None:
    cl.init(mode="normal")
    cl.set_mode("debug")
    assert cl.get_logger().mode == "debug"


def test_set_theme_proxy() -> None:
    cl.init(theme="default")
    cl.set_theme("hacker")
    assert cl.get_logger().theme_name == "hacker"


def test_introspection_helpers() -> None:
    assert "info" in cl.available_levels()
    assert "normal" in cl.available_modes()
    assert "default" in cl.available_themes()
    assert "dalek" in cl.available_execution_modes()


def test_init_replaces_existing_logger(tmp_path) -> None:
    cl.init(mode="normal", log_dir=str(tmp_path), app_name="first")
    first_path = cl.get_logger().log_file_path
    cl.init(mode="debug", log_dir=str(tmp_path), app_name="second")
    second_path = cl.get_logger().log_file_path
    assert first_path != second_path

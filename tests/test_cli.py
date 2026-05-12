"""Tests for argparse helpers."""
from __future__ import annotations

import argparse

import pytest

import color_logger as cl
from color_logger import api
from color_logger.cli import add_logger_args, apply_logger_args


@pytest.fixture(autouse=True)
def reset_default():
    api._default = None
    api._warned_uninit = False
    yield
    api.shutdown()


def _parse(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    add_logger_args(parser)
    return parser.parse_args(argv)


def test_debug_shortcut() -> None:
    args = _parse(["--debug"])
    apply_logger_args(args)
    assert cl.get_logger().mode == "debug"


def test_verbose_shortcut() -> None:
    args = _parse(["--verbose"])
    apply_logger_args(args)
    assert cl.get_logger().mode == "verbose"


def test_explicit_mode_wins_when_no_shortcut() -> None:
    args = _parse(["--mode", "quiet"])
    apply_logger_args(args)
    assert cl.get_logger().mode == "quiet"


def test_debug_shortcut_overrides_mode() -> None:
    """If both --debug and --mode are given, --debug takes precedence (it's the shortcut)."""
    args = _parse(["--debug", "--mode", "quiet"])
    apply_logger_args(args)
    assert cl.get_logger().mode == "debug"


def test_no_args_defaults_to_normal() -> None:
    args = _parse([])
    apply_logger_args(args)
    assert cl.get_logger().mode == "normal"


def test_execution_modes_stack() -> None:
    args = _parse(["--execution", "dalek", "--execution", "toast"])
    apply_logger_args(args)
    assert {"dalek", "toast"} <= cl.get_logger().execution_modes


def test_no_color_flag(tmp_path) -> None:
    args = _parse(["--no-color", "--log-dir", str(tmp_path)])
    apply_logger_args(args)
    assert cl.get_logger().force_no_color is True


def test_invalid_mode_rejected_by_argparse() -> None:
    with pytest.raises(SystemExit):
        _parse(["--mode", "nonsense"])

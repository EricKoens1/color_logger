"""Module-level facade — init once, log anywhere.

Mirrors stdlib `logging`'s pattern: there's a default logger; calling code
just imports `log` / `log_input` and uses them.
"""
from __future__ import annotations

import os
import sys
from typing import Any

from color_logger.input import log_input as _log_input_impl
from color_logger.logger import ColorLogger
from color_logger.modes import EXECUTION_MODES

_default: ColorLogger | None = None
_warned_uninit = False


def init(
    mode: str = "normal",
    execution_modes: set[str] | None = None,
    theme: str = "default",
    log_dir: str | os.PathLike[str] | None = None,
    app_name: str = "app",
    retention: int | None = 30,
    file_mode: str = "per_run",
    force_no_color: bool = False,
) -> ColorLogger:
    """Initialize the default logger. Safe to call multiple times — replaces
    any existing default logger.
    """
    global _default
    if _default is not None:
        _default.close()
    _default = ColorLogger(
        mode=mode,
        execution_modes=execution_modes,
        theme=theme,
        log_dir=log_dir,
        app_name=app_name,
        retention=retention,
        file_mode=file_mode,
        force_no_color=force_no_color,
    )
    return _default


def get_logger() -> ColorLogger:
    """Return the default logger, creating a fallback if uninitialized.

    Fallback emits a one-time warning to stderr so the caller knows to add
    `init()`. The fallback has plain console output and no file logging.
    """
    global _default, _warned_uninit
    if _default is None:
        if not _warned_uninit:
            print(
                "[color_logger] WARNING: log() called before init(); using defaults.",
                file=sys.stderr,
            )
            _warned_uninit = True
        _default = ColorLogger()
    return _default


def log(message: str, level: str = "info", exception: BaseException | None = None) -> None:
    # Frame skip walks: _caller_location → _build_message → write_record →
    # ColorLogger.log → api.log → user code. That's 5 hops past
    # _caller_location's own frame.
    get_logger().log(message, level, exception=exception, _track_skip=5)


def log_input(prompt: str, sensitive: bool = False) -> str:
    return _log_input_impl(prompt, sensitive=sensitive, logger=get_logger())


def set_mode(mode: str) -> None:
    get_logger().set_mode(mode)


def set_theme(theme: str) -> None:
    get_logger().set_theme(theme)


def add_execution_mode(name: str) -> None:
    get_logger().add_execution_mode(name)


def remove_execution_mode(name: str) -> None:
    get_logger().remove_execution_mode(name)


def shutdown() -> None:
    """Flush and close the default logger. Optional — process exit also closes the file handle."""
    global _default
    if _default is not None:
        _default.close()
        _default = None


# Diagnostics for callers
def available_modes() -> list[str]:
    from color_logger.modes import all_mode_names

    return all_mode_names()


def available_themes() -> list[str]:
    from color_logger.themes import available_themes as _at

    return _at()


def available_levels() -> list[str]:
    from color_logger.levels import all_level_names

    return all_level_names()


def available_execution_modes() -> set[str]:
    return set(EXECUTION_MODES)

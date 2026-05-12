"""color_logger — drop-in colored logger with themes, modes, and fun levels.

Public API:

    from color_logger import init, log, log_input

    init(mode="debug", theme="hacker", log_dir="logs", app_name="my-app")
    log("Hello", "info")
    name = log_input("Your name: ")

For CLI integration, see `color_logger.cli`.
For per-level intent, see LEVELS.md in the package source.
"""
from color_logger.api import (
    add_execution_mode,
    available_execution_modes,
    available_levels,
    available_modes,
    available_themes,
    get_logger,
    init,
    log,
    log_input,
    remove_execution_mode,
    set_mode,
    set_theme,
    shutdown,
)
from color_logger.logger import ColorLogger

__all__ = [
    "ColorLogger",
    "add_execution_mode",
    "available_execution_modes",
    "available_levels",
    "available_modes",
    "available_themes",
    "get_logger",
    "init",
    "log",
    "log_input",
    "remove_execution_mode",
    "set_mode",
    "set_theme",
    "shutdown",
]

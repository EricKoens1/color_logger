"""Format and emit a single log record to console + file."""
from __future__ import annotations

import inspect
import os
import sys
import traceback
from datetime import datetime
from pathlib import Path
from typing import IO

from color_logger.colors import ANSI_RESET
from color_logger.levels import LevelConfig


def _now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _supports_color(stream: IO[str]) -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("TERM") == "dumb":
        return False
    return bool(getattr(stream, "isatty", lambda: False)())


def _caller_location(skip_frames: int) -> str:
    """Return ' [File: x.py, Line: 12, Func: foo]' for the calling site.

    `skip_frames` walks past internal frames so we land at the user code.
    """
    frame = inspect.currentframe()
    for _ in range(skip_frames):
        if frame is None:
            return ""
        frame = frame.f_back
    if frame is None:
        return ""
    fname = os.path.basename(frame.f_code.co_filename)
    return f" [File: {fname}, Line: {frame.f_lineno}, Func: {frame.f_code.co_name}]"


def _apply_transform(message: str, transform: str | None) -> str:
    if transform == "upper":
        return message.upper()
    return message


def _build_message(
    level: LevelConfig,
    message: str,
    timestamp_for_console: bool,
    track_skip: int,
    exception: BaseException | None,
) -> tuple[str, str]:
    """Return (console_text, file_text). Both pre-color, no ANSI yet."""
    body = _apply_transform(message, level.transform)

    parts: list[str] = []
    file_parts: list[str] = []

    # File always gets timestamp (per spec).
    file_ts = f"[{_now_str()}] " if level.show_timestamp_file else ""
    console_ts = f"[{_now_str()}] " if timestamp_for_console else ""

    tag = level.display_prefix()
    tag_str = f"{tag} " if tag else ""

    emoji_str = f"{level.emoji} " if level.emoji else ""

    suffix = ""
    if level.track_source:
        suffix += _caller_location(skip_frames=track_skip)
    if level.include_traceback and exception is not None:
        tb = "".join(traceback.format_exception(type(exception), exception, exception.__traceback__))
        suffix += "\n" + tb.rstrip()

    console_text = f"{console_ts}{tag_str}{emoji_str}{body}{suffix}"
    file_text = f"{file_ts}{tag_str}{emoji_str}{body}{suffix}"
    return console_text, file_text


def write_record(
    level: LevelConfig,
    message: str,
    *,
    visible_on_console: bool,
    theme: dict[str, dict[str, str]],
    file_handle: IO[str] | None,
    console_stream: IO[str] | None,
    use_colors: bool,
    track_skip: int,
    exception: BaseException | None = None,
) -> None:
    """Write a single record. `visible_on_console` is the mode-filter result."""
    timestamp_for_console = level.show_timestamp_console
    console_text, file_text = _build_message(
        level, message, timestamp_for_console, track_skip, exception
    )

    if visible_on_console and console_stream is not None:
        if use_colors:
            slot = theme.get(level.name, {})
            fg = slot.get("fg", "")
            bg = slot.get("bg", "")
            console_stream.write(f"{fg}{bg}{console_text}{ANSI_RESET}\n")
        else:
            console_stream.write(console_text + "\n")
        console_stream.flush()

    if file_handle is not None:
        file_handle.write(file_text + "\n")
        file_handle.flush()


__all__ = ["_supports_color", "write_record"]

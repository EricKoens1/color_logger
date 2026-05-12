"""ColorLogger — the runtime instance. Manages mode, theme, file handle."""
from __future__ import annotations

import os
import sys
from datetime import datetime
from pathlib import Path
from typing import IO

from color_logger.levels import LEVELS, get_level
from color_logger.modes import EXECUTION_MODES, visible_levels
from color_logger.themes import load_theme
from color_logger.writer import _supports_color, write_record


class ColorLogger:
    """A configurable logger instance.

    Most projects will use the module-level `init()` + `log()` proxy and never
    instantiate this directly. Direct use is reserved for tests or scenarios
    that need a second logger with different settings.
    """

    def __init__(
        self,
        mode: str = "normal",
        execution_modes: set[str] | None = None,
        theme: str = "default",
        log_dir: str | os.PathLike[str] | None = None,
        app_name: str = "app",
        retention: int | None = 30,
        file_mode: str = "per_run",
        force_no_color: bool = False,
    ) -> None:
        self.mode = mode
        self.execution_modes = set(execution_modes or set())
        self.app_name = app_name
        self.retention = retention
        self.file_mode = file_mode
        self.force_no_color = force_no_color

        self._theme_name = theme
        self._theme = load_theme(theme)
        self._visible = visible_levels(mode, self.execution_modes)

        # _console_stream is a property that resolves sys.stdout dynamically;
        # the override slot lets tests pin a specific stream (e.g. StringIO).
        self._console_stream_override: IO[str] | None = None
        self._use_colors = (not force_no_color) and _supports_color(sys.stdout)

        self._log_dir: Path | None = Path(log_dir) if log_dir else None
        self._file_handle: IO[str] | None = None
        if self._log_dir is not None:
            self._open_log_file()
            self._enforce_retention()

    @property
    def _console_stream(self) -> IO[str] | None:
        """Resolve the console output stream dynamically.

        Defaults to current `sys.stdout` so writes follow `print()` semantics
        (important under pytest, which swaps sys.stdout per phase). An explicit
        override is honored when set — used by tests that pin a `StringIO`.
        """
        if self._console_stream_override is not None:
            return self._console_stream_override
        return sys.stdout

    @_console_stream.setter
    def _console_stream(self, value: IO[str] | None) -> None:
        self._console_stream_override = value

    # --- file handling ---

    def _open_log_file(self) -> None:
        assert self._log_dir is not None
        self._log_dir.mkdir(parents=True, exist_ok=True)
        if self.file_mode == "append":
            path = self._log_dir / f"{self.app_name}.log"
            self._file_handle = open(path, "a", encoding="utf-8")
        else:
            ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            path = self._log_dir / f"{ts}_{self.app_name}.log"
            self._file_handle = open(path, "w", encoding="utf-8")
        self._log_file_path = path

    def _enforce_retention(self) -> None:
        if self.retention is None or self._log_dir is None or self.file_mode == "append":
            return
        files = sorted(
            (p for p in self._log_dir.glob(f"*_{self.app_name}.log") if p.is_file()),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        for old in files[self.retention :]:
            try:
                old.unlink()
            except OSError:
                pass

    @property
    def log_file_path(self) -> Path | None:
        return getattr(self, "_log_file_path", None)

    # --- runtime config changes ---

    def set_mode(self, mode: str) -> None:
        self.mode = mode
        self._visible = visible_levels(mode, self.execution_modes)

    def add_execution_mode(self, name: str) -> None:
        if name in EXECUTION_MODES:
            self.execution_modes.add(name)
            self._visible = visible_levels(self.mode, self.execution_modes)

    def remove_execution_mode(self, name: str) -> None:
        self.execution_modes.discard(name)
        self._visible = visible_levels(self.mode, self.execution_modes)

    def set_theme(self, theme: str) -> None:
        self._theme = load_theme(theme)
        self._theme_name = theme

    @property
    def theme_name(self) -> str:
        return self._theme_name

    # --- the actual logging entry point ---

    def log(
        self,
        message: str,
        level: str = "info",
        exception: BaseException | None = None,
        _track_skip: int = 4,
        _console: bool = True,
    ) -> None:
        """Emit a log record. `_track_skip` controls source-tracking depth.

        Default 4 assumes direct call (ColorLogger.log → write_record →
        _build_message → _caller_location). Module-level `api.log()` passes 5
        to skip its own proxy frame. `log_input` passes one more to skip
        itself too.

        `_console=False` suppresses console output (file still gets the
        record). Used by `log_input` so the typed response — already echoed
        by the terminal — does not double on console.
        """
        cfg = get_level(level)
        is_visible_console = cfg.name in self._visible and _console

        write_record(
            cfg,
            message,
            visible_on_console=is_visible_console,
            theme=self._theme,
            file_handle=self._file_handle,
            console_stream=self._console_stream,
            use_colors=self._use_colors,
            track_skip=_track_skip,
            exception=exception,
        )

        # Dalek mode: pause after EXPLAIN messages.
        if cfg.name == "explain" and "dalek" in self.execution_modes and is_visible_console:
            try:
                input("[EXPLAIN] PRESS ENTER TO CONTINUE...")
            except (EOFError, KeyboardInterrupt):
                pass

    def close(self) -> None:
        if self._file_handle is not None:
            try:
                self._file_handle.close()
            except OSError:
                pass
            self._file_handle = None

    def __enter__(self) -> "ColorLogger":
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()

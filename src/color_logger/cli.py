"""argparse helpers — every project plugs the same flags in the same way."""
from __future__ import annotations

import argparse

from color_logger.api import init
from color_logger.modes import EXECUTION_MODES, all_mode_names


def add_logger_args(parser: argparse.ArgumentParser) -> None:
    """Add --mode/--theme/--debug/--verbose/--no-color/--log-dir to a parser."""
    parser.add_argument("--mode", choices=all_mode_names(), help="Output mode")
    parser.add_argument("--theme", help="Theme name (bundled) or path to a theme JSON")
    parser.add_argument(
        "--execution",
        action="append",
        choices=sorted(EXECUTION_MODES),
        default=[],
        help="Execution mode flag (repeatable: --execution dalek --execution toast)",
    )
    parser.add_argument("--debug", action="store_true", help="Shortcut for --mode debug")
    parser.add_argument("--verbose", action="store_true", help="Shortcut for --mode verbose")
    parser.add_argument("--no-color", action="store_true", help="Disable ANSI colors")
    parser.add_argument("--log-dir", help="Directory for log files (omit to disable file logging)")


def apply_logger_args(args: argparse.Namespace, app_name: str = "app") -> None:
    """Call init() with values from a parsed args namespace."""
    if args.debug:
        mode = "debug"
    elif args.verbose:
        mode = "verbose"
    elif args.mode:
        mode = args.mode
    else:
        mode = "normal"

    init(
        mode=mode,
        execution_modes=set(args.execution or []),
        theme=args.theme or "default",
        log_dir=args.log_dir,
        app_name=app_name,
        force_no_color=args.no_color,
    )

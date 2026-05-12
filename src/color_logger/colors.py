"""ANSI color name table.

Themes specify color *names* (e.g. "bright_green") rather than raw escape
codes. This module maps names to ANSI sequences. Empty strings stay empty —
that lets a theme leave a slot blank to mean "no color override."
"""
from __future__ import annotations

ANSI_RESET = "\033[0m"

ANSI_FORE: dict[str, str] = {
    "": "",
    "black": "\033[30m",
    "red": "\033[31m",
    "green": "\033[32m",
    "yellow": "\033[33m",
    "blue": "\033[34m",
    "magenta": "\033[35m",
    "cyan": "\033[36m",
    "white": "\033[37m",
    "gray": "\033[90m",
    "bright_black": "\033[90m",
    "bright_red": "\033[91m",
    "bright_green": "\033[92m",
    "bright_yellow": "\033[93m",
    "bright_blue": "\033[94m",
    "bright_magenta": "\033[95m",
    "bright_cyan": "\033[96m",
    "bright_white": "\033[97m",
    "dim_gray": "\033[2;37m",
}

ANSI_BACK: dict[str, str] = {
    "": "",
    "black": "\033[40m",
    "red": "\033[41m",
    "green": "\033[42m",
    "yellow": "\033[43m",
    "blue": "\033[44m",
    "magenta": "\033[45m",
    "cyan": "\033[46m",
    "white": "\033[47m",
    "bright_black": "\033[100m",
    "bright_red": "\033[101m",
    "bright_green": "\033[102m",
    "bright_yellow": "\033[103m",
    "bright_blue": "\033[104m",
    "bright_magenta": "\033[105m",
    "bright_cyan": "\033[106m",
    "bright_white": "\033[107m",
}


def fore(name: str) -> str:
    return ANSI_FORE.get(name.lower(), "") if name else ""


def back(name: str) -> str:
    return ANSI_BACK.get(name.lower(), "") if name else ""

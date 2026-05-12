"""log_input — a logged-and-themed wrapper around builtin input/getpass."""
from __future__ import annotations

from getpass import getpass

from color_logger.colors import ANSI_RESET


def log_input(
    prompt: str,
    sensitive: bool = False,
    *,
    logger,
) -> str:
    """Prompt the user and log the response.

    Sensitive prompts use `getpass()` and the logged response is masked.
    The prompt itself goes through the logger's `input` level for theming.
    """
    cfg_input = logger._theme.get("input", {})  # type: ignore[attr-defined]
    fg = cfg_input.get("fg", "")
    bg = cfg_input.get("bg", "")
    use_colors = getattr(logger, "_use_colors", False)
    themed_prompt = f"{fg}{bg}{prompt}{ANSI_RESET}" if use_colors else prompt

    # Skip walks: _caller_location → _build_message → write_record →
    # ColorLogger.log → log_input → user. That's 5 hops past
    # _caller_location's frame.
    #
    # _console=False: input()/getpass() already showed the themed prompt and
    # (for non-sensitive) echoed the response via terminal line discipline.
    # Re-emitting on console would double the line. The file log still gets
    # the full prompt+response transcript.
    if sensitive:
        response = getpass(themed_prompt)
        logger.log(f"{prompt}****", "input", _track_skip=5, _console=False)
    else:
        response = input(themed_prompt)
        logger.log(f"{prompt}{response}", "input", _track_skip=5, _console=False)
    return response

# color_logger

A drop-in colored logger for Python projects. Designed to be imported the same way from any of Eric's tools, with no external runtime dependencies.

© 2026 Eric Koens. All rights reserved.

**Features:**
- 26 log levels with intent-driven naming (`info`, `debug`, `success`, `audit`, `toast`, `whisper`, `explain`, …)
- 10 bundled themes
- Mode-based visibility (`normal`, `debug`, `verbose`, `quiet`, `silent`, `performance`, `tracking`, `secure`)
- Execution-mode flags that stack: `dalek` (theatrical EXPLAIN narration), `toast`, `sassy`
- Per-level config: console timestamp on/off, source-tracking, traceback, prefix tag, transform
- Always-timestamped file output, always-uncolored
- Argparse helper — every project gets the same CLI flags
- Stdlib only

**Companion docs:**
- [DESIGN.md](DESIGN.md) — architecture
- [LEVELS.md](LEVELS.md) — what each level is for
- [MODES.md](MODES.md) — what each mode shows
- [THEMES.md](THEMES.md) — theme list + custom-theme schema

---

## Install

```bash
pip install -e /home/eric/Development/programming/projects/shared/color_logger
```

Editable install means edits to the package show up in every consumer immediately, no reinstall needed.

---

## Quick start

```python
from color_logger import init, log, log_input

init(
    mode="debug",
    theme="hacker",
    log_dir="~/.local/share/my-app/logs",
    app_name="my-app",
)

log("Connected to database.", "database")
log("Loaded 42 records.", "debug")
log("Migration applied.", "success")

name = log_input("Your name: ")
password = log_input("Password: ", sensitive=True)
```

After `init()`, any module can `from color_logger import log` and start logging — no `config` to thread through. Like stdlib `logging`.

---

## Argparse helper

```python
import argparse
from color_logger.cli import add_logger_args, apply_logger_args

parser = argparse.ArgumentParser()
add_logger_args(parser)
parser.add_argument("--my-flag")
args = parser.parse_args()

apply_logger_args(args, app_name="my-app")
```

This adds `--mode`, `--theme`, `--execution`, `--debug`, `--verbose`, `--no-color`, `--log-dir`. See [MODES.md](MODES.md).

---

## Multiple loggers

For tests or multi-config scenarios, instantiate `ColorLogger` directly:

```python
from color_logger import ColorLogger

quiet = ColorLogger(mode="quiet", theme="mono")
quiet.log("only this logger gets this", "info")
```

The module-level `log()` only ever talks to the logger from the most recent `init()` call.

---

## Testing

```bash
pip install -e ".[dev]"
pytest
```

48 tests covering levels, modes, themes, writer, API proxy, and CLI helpers.

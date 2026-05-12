# color_logger — Design

**Status:** Draft for review. No package code written yet — this document is the review gate before implementation.

---

## Goals

1. **Drop-in for any of Eric's projects.** Install once, `from color_logger import log`.
2. **Rich per-level config.** Each level controls its own colors, timestamp, source tracking, traceback, emoji, prefix.
3. **Mode-based filtering.** `--mode debug|verbose|normal|quiet|...` changes which levels show on console.
4. **Fun levels stay.** sarcasm, toast, whisper, secret, dalek mode — all preserved.
5. **File logging always gets timestamps.** Console output only timestamps certain levels (the thing Eric asked for).
6. **Initialize once, use anywhere.** Fix NewProject's config-threaded-everywhere pain.
7. **Ship a `LEVELS.md`** so the intent behind each level survives Eric's memory.

## Public API

The headline API. This is what calling projects see:

```python
# At program startup, exactly once:
from color_logger import init, log, log_input

init(
    mode="debug",                  # or from CLI args
    theme="default",
    log_dir="~/.local/share/my-app/logs",  # optional; None = no file logging
    app_name="my-app",
)

# Anywhere else, no config needed:
log("User logged in", "success")
log("Connecting to database", "database")
log("Loop iteration 42", "debug")

name = log_input("Your name: ")
password = log_input("Password: ", sensitive=True)
```

**The "init once, reach when needed" pattern.** Under the hood there is a module-level `_logger` instance. `init()` populates it; `log()` reads it. This is exactly how stdlib `logging` works and what fixes NewProject's plumbing problem.

**Forgot to call `init()`?** The first `log()` call emits a one-time warning and falls back to plain `print()` with no colors and no file output. Your program keeps working; you notice; you add `init()`.

**Explicit override escape hatch** (for testing or multi-config scenarios):

```python
from color_logger import ColorLogger

custom = ColorLogger(mode="quiet", theme="hacker", log_dir="./logs")
custom.log("only this logger gets this", "info")
```

The module-level `log()` is just a proxy to the default `ColorLogger` that `init()` populates.

### Secondary API

```python
from color_logger import (
    log, log_input, init, ColorLogger,
    set_mode, set_theme,           # change at runtime
    available_modes, available_themes, available_levels,  # introspection
)
```

`set_mode()` and `set_theme()` let an interactive app change visibility without tearing down the logger.

### CLI helper

Instead of every project re-rolling its own argparse for `--mode`/`--theme`/`--debug`, the package ships:

```python
from color_logger.cli import add_logger_args, apply_logger_args

parser = argparse.ArgumentParser()
add_logger_args(parser)              # adds --mode, --theme, --log-dir, --debug, --verbose
parser.add_argument("--my-own-flag") # your project's args
args = parser.parse_args()

apply_logger_args(args)              # calls init() with the right values
```

`--debug` is shorthand for `--mode debug`. `--verbose` is shorthand for `--mode verbose`.

## Level config — the per-level dataclass

Each level is a structured config, not a raw dict:

```python
@dataclass(frozen=True)
class LevelConfig:
    name: str
    forecolor: str = ""         # theme token, resolved by theme file
    backcolor: str = ""
    emoji: str = ""             # optional prefix emoji
    prefix: str | None = None   # None = f"[{name.upper()}]"; "" = no prefix
    show_tag: bool = True       # prepend the prefix?
    show_timestamp_console: bool = False  # <-- the new knob Eric asked for
    show_timestamp_file: bool = True      # file always gets timestamps by default
    track_source: bool = False  # append " [File: X, Line: Y, Func: Z]"?
    include_traceback: bool = False  # append active traceback?
    transform: str | None = None  # "upper" (for dalek EXPLAIN), etc.
    modes_visible_in: list[str] = field(default_factory=list)  # which modes show this
```

### Default timestamp visibility

Per your feedback (INFO no timestamps, WARNING/DEBUG yes):

| Level | Console timestamp | File timestamp |
|---|---|---|
| info | no | yes |
| success | no | yes |
| ui / menu | no | yes |
| input | no | yes |
| startup / shutdown | no | yes |
| toast / whisper / sarcasm / secret | no | yes |
| debug | **yes** | yes |
| warning | **yes** | yes |
| error | **yes** | yes |
| critical / fatal | **yes** | yes |
| audit | **yes** | yes |
| performance | **yes** | yes |
| tracking / track | **yes** | yes |
| explain | no | yes |
| all others | sensible default based on severity | yes |

File output always timestamps everything — that was your instinct and it is correct. Console is the selective one.

### Source tracking and traceback

- DEBUG, WARNING, ERROR, CRITICAL, FATAL — track source location (file:line:func).
- ERROR, CRITICAL, FATAL — include traceback when an exception is in scope.

Matches ProjectTemplate's behavior but now per-level-configurable instead of hardcoded in `write_log`.

## Modes — what shows when

Mode is a view filter on console output. **File output logs everything regardless of mode.** That way your log files are always forensic-complete.

| Mode | What shows on console |
|---|---|
| **normal** *(default)* | info, success, warning, error, critical, fatal, ui, menu, input, startup, shutdown, event, database — the "daily driver" set |
| **debug** | normal + debug, tracking, security, performance, audit |
| **verbose** | everything except fun-only levels (toast, sarcasm, whisper) |
| **quiet** | info, input, warning, error, critical, fatal only |
| **silent** | error, critical, fatal only |
| **performance** | performance, analytics, startup, shutdown only |
| **tracking** | tracking, debug, info only |
| **secure** | security, audit, error, critical, fatal only |
| **dalek** *(execution mode)* | normal + explain; EXPLAIN messages are uppercased and pause with "Press Enter to continue" |
| **toast** *(execution mode, stacks with normal)* | adds toast-themed celebration on success |
| **sassy** *(execution mode, stacks with normal)* | enables sarcasm level |

Output modes are mutually exclusive (pick one). Execution modes are orthogonal flavors you can stack (`--mode debug --execution dalek`).

**This table lives in `MODES.md`** so you do not have to re-derive it by reading code.

## Themes

Port all 10 ProjectTemplate themes: dark, default, grayscale, hacker, high-contrast, light, mono, retro, sunrise, vintage. Plus NewProject's themes for good measure (dark/light/default already overlap — just fill in gaps).

Theme files ship as package data at `color_logger/data/themes/*.json`.

User can override with a project-local theme file by passing `init(theme="/path/to/my_theme.json")` — absolute path triggers file-path mode, bare name triggers bundled-theme lookup.

**Theme schema:**

```json
{
  "theme_name": "Hacker",
  "info":    {"forecolor": "bright_green", "backcolor": "black"},
  "debug":   {"forecolor": "green", "backcolor": "black"},
  "error":   {"forecolor": "bright_red", "backcolor": "black"},
  ...
}
```

Color names (not raw ANSI) — human-readable and portable. A `color_codes.py` table maps names to ANSI. This is NewProject's approach and it is strictly better than ProjectTemplate's raw `[91m` in JSON.

## File logging

- **On by default** when `log_dir` is passed to `init()`.
- **Off entirely** when `log_dir=None`.
- Filename: `{timestamp}_{app_name}.log` (matches existing pattern).
- **Retention:** keep last N files (default 30). A `retention=N` kwarg to `init()`; `retention=None` disables.
- **Append vs per-run:** per-run is the default to match existing behavior. `file_mode="append"` kwarg for single-file projects.

Files always log every level regardless of mode. Colors are stripped from file output.

## TTY detection + `NO_COLOR`

- `sys.stdout.isatty()` false → strip color codes.
- `NO_COLOR` env var set (to anything) → strip color codes.
- `TERM=dumb` → strip color codes.
- `--no-color` CLI flag (added by `add_logger_args`) → strip color codes.

File output is always stripped (never colored). This was already correct in ProjectTemplate.

## Package layout

```
shared/color_logger/
├── pyproject.toml                  ← installable as `color_logger`
├── README.md                       ← install + usage
├── LEVELS.md                       ← intent doc for each level — the thing that was missing
├── MODES.md                        ← mode → levels table
├── THEMES.md                       ← theme list with descriptions
├── DESIGN.md                       ← this file
├── src/color_logger/
│   ├── __init__.py                 ← public API exports
│   ├── api.py                      ← init(), log(), log_input(), set_mode(), set_theme(), proxies
│   ├── logger.py                   ← ColorLogger class
│   ├── levels.py                   ← LevelConfig dataclass + registry
│   ├── modes.py                    ← Mode → {levels visible} registry
│   ├── themes.py                   ← theme loader
│   ├── colors.py                   ← ANSI color name table
│   ├── writer.py                   ← console + file output
│   ├── input.py                    ← log_input wrapper
│   ├── cli.py                      ← argparse helpers
│   └── data/
│       ├── levels.json             ← default LevelConfig per level
│       ├── modes.json              ← default mode → levels map
│       └── themes/
│           ├── default.json
│           ├── hacker.json
│           └── ...10 total
└── tests/
    ├── test_levels.py
    ├── test_modes.py
    ├── test_writer.py
    ├── test_themes.py
    └── test_cli.py
```

## Dependencies

**Zero external runtime deps.** Everything is stdlib. Matches Eric's student-planner preference (only `platformdirs`) and keeps the package genuinely drop-in.

Dev deps: `pytest` only.

## Full level list (from LEVELS.md draft)

19 levels (ProjectTemplate) + extras from NewProject, de-duplicated:

**Operational:** info, debug, success, warning, error, critical, fatal
**Lifecycle:** startup, shutdown
**Diagnostic:** tracking, performance, analytics, audit
**Domain:** database, network, security, lock
**UI:** ui, menu, input
**Fun / flavor:** explain, toast, sarcasm, whisper, secret, event

25 total. Full descriptions live in `LEVELS.md` (to be written next).

## What is explicitly out of scope

- Rotating log handlers (beyond simple "keep last N")
- Remote log shipping
- Structured JSON logs
- Async logging
- Auth, menus, progress bars, threading — those live in `_reference/NewProject_other/` and become their own packages someday

---

## Review checklist

Eric, please confirm / reject each:

- [ ] **Init-once pattern** instead of config-threaded-everywhere. (This is the biggest change from NewProject.)
- [ ] **Per-level console timestamp** config — your main tweak, list above.
- [ ] **Modes table** — modes and their level-visibility sets. Any additions or changes?
- [ ] **Level list** — 25 levels listed above. Any to cut, add, or rename?
- [ ] **Package layout** — flat `color_logger/` package with sibling LEVELS/MODES/THEMES docs. Any preferred alternatives?
- [ ] **Zero external deps** — no `colorama`, no `rich`. Pure stdlib.
- [ ] **All 10 ProjectTemplate themes** get ported. Good?
- [ ] **Color names in theme JSON** (not raw ANSI) — borrowed from NewProject. Cleaner. Good?
- [ ] **`--debug` / `--verbose` / `--mode <name>`** as CLI flags provided by the package helper.

Once you sign off, next step is writing `LEVELS.md` for your review, then implementation.

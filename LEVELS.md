# Log Levels

The intent and recommended use for each of the 25 log levels in `color_logger`.

If you find yourself unsure which level to use, **default to `info`**. The fancy levels exist for when they fit naturally — never force a message into one.

> **Convention:** Level names in code and config are lowercase (`log("...", "info")`). On output the prefix is uppercased (`[INFO]`).

---

## Operational

The day-to-day levels every project will use.

### `info`
**Color (default theme):** cyan
**Console timestamp:** off
**Use for:** Normal user-facing operational messages. The default if no other level fits.
**Example:** `log("Connected to database.", "info")`

### `debug`
**Color:** gray
**Console timestamp:** on. **Source location:** on (`[File: x.py, Line: 42, Func: do_thing]`).
**Use for:** Diagnostic detail useful when troubleshooting — variable values, branch decisions, loop progress. Only shown in `debug` or `verbose` mode.
**Example:** `log(f"Found {len(rows)} rows matching filter.", "debug")`

### `success`
**Color:** green
**Console timestamp:** off
**Use for:** A discrete unit of work completed correctly. Pairs naturally with `info` for setup steps.
**Example:** `log("Migration applied successfully.", "success")`

### `warning`
**Color:** bright yellow
**Console timestamp:** on. **Source location:** on.
**Use for:** Something unexpected but recoverable. The program continues. The user should know but does not need to act immediately.
**Example:** `log("Config field 'theme' missing — falling back to default.", "warning")`

### `error`
**Color:** red
**Console timestamp:** on. **Source location:** on. **Traceback:** on (when an exception is in scope).
**Use for:** A real failure of the operation in progress. Recoverable at a higher level — the program does not exit.
**Example:** `log(f"Failed to save user: {e}", "error", exception=e)`

### `critical`
**Color:** bright red on dark background
**Console timestamp:** on. **Source location:** on. **Traceback:** on.
**Use for:** A failure that compromises the running program. Some functionality will not work, but other parts may continue. Louder than `error`, less terminal than `fatal`.
**Example:** `log("Lost connection to database mid-transaction.", "critical")`

### `fatal`
**Color:** bright white on red background
**Console timestamp:** on. **Source location:** on. **Traceback:** on.
**Use for:** The program is about to exit. The last thing you log before `sys.exit(1)`.
**Example:** `log("Cannot start — config file is missing required keys.", "fatal"); sys.exit(1)`

---

## Lifecycle

For program-level entry and exit.

### `startup`
**Color:** bright cyan
**Console timestamp:** off
**Console in normal mode:** hidden (file-log only). Visible under `--debug` / `--verbose`.
**Use for:** "Program is starting" file-log markers. Bookend each run for postmortem reading.
**Example:** `log("Student Planner starting", "startup")`

### `shutdown`
**Color:** magenta
**Console timestamp:** off
**Console in normal mode:** hidden (file-log only). Visible under `--debug` / `--verbose`.
**Use for:** "Program exited cleanly" file-log markers. The mirror of `startup`.
**Example:** `log("Student Planner exiting", "shutdown")`

---

## Diagnostic

For instrumentation and observability — usually only visible in non-default modes.

### `tracking`
**Color:** blue
**Console timestamp:** on. **Source location:** on.
**Use for:** Tracing the flow of execution between modules. "Now entering X.", "Transferring control to Y." Useful for understanding what called what when reading logs after the fact.
**Example:** `log("Transferring control to main_menu().", "tracking")`

### `performance`
**Color:** bright cyan
**Console timestamp:** on
**Use for:** Timing measurements, query durations, throughput stats.
**Example:** `log(f"Query took {ms:.1f}ms ({rows} rows).", "performance")`

### `analytics`
**Color:** bright cyan
**Console timestamp:** on
**Use for:** Higher-level usage stats — counts, distributions, aggregate facts about the run. The "what happened over the whole session" complement to `performance`'s point-in-time numbers.
**Example:** `log(f"Session complete: {assignments_added} added, {grades_recorded} graded.", "analytics")`

### `audit`
**Color:** yellow
**Console timestamp:** on. **Source location:** on.
**Use for:** Security-relevant events that need a paper trail — login attempts, permission changes, sensitive data access. Always wants to be in the file log even when off-console.
**Example:** `log(f"Admin user '{name}' deleted record id={id}.", "audit")`

---

## Domain

Specialized levels for specific subsystems. Use when you want logs from that subsystem to stand out visually.

### `database`
**Color:** bright magenta
**Console timestamp:** off (use `performance` if timing the query)
**Console in normal mode:** hidden (file-log only). Visible under `--debug` / `--verbose`.
**Use for:** DB connections, schema migrations, transactions starting/committing/rolling back. *Not* for individual SELECT/INSERT — those are `debug`. This level is for DB lifecycle events.
**Example:** `log("Schema initialized at version 3.", "database")`

### `network`
**Color:** bright blue
**Console timestamp:** off
**Use for:** HTTP requests, API calls, socket activity. Like `database` but for the network.
**Example:** `log(f"GET https://api.example.com/users → 200 OK", "network")`

### `security`
**Color:** white on red background (default theme)
**Console timestamp:** on. **Source location:** on.
**Use for:** Auth failures, suspicious input, sanitization rejections. Anything where someone might be trying something they should not. Stronger visual than `audit` because these events demand attention.
**Example:** `log("Failed login attempt for user 'admin' from 10.0.0.5.", "security")`

### `lock`
**Color:** bright yellow on black
**Console timestamp:** off
**Use for:** Acquiring/releasing locks, mutex/semaphore activity, file-lock events. Niche — most projects will not use this.
**Example:** `log("Acquired write lock on tracker.db.", "lock")`

---

## User Interface

For text the user interacts with directly. **Never use these for diagnostic info** — that is what `info`/`debug` are for.

### `ui`
**Color:** white
**Console timestamp:** off
**Use for:** General UI text that does not fit `menu` or `input`. Section headers, list rows, decorative output. Often interchangeable with `info` — choose `ui` when the message is *display*, `info` when it is *event*.
**Example:** `log("--- Current Classes ---", "ui")`

### `menu`
**Color:** cyan
**Console timestamp:** off
**Use for:** Menu options, submenu entries. Specifically the structural menu prints (`"  1. My Info"`).
**Example:** `log("  1. My Info", "menu")`

### `input`
**Color:** yellow
**Console timestamp:** off
**Use for:** Text shown alongside input prompts. Almost always go through `log_input()` rather than calling `log()` with this level directly — `log_input` handles the prompt + the response logging.
**Example:** `name = log_input("Your name: ")`

---

## Fun / flavor

The personality levels. They are colorful, situational, and **completely optional** — a project can ignore them entirely. Eric uses these as "easter eggs" sprinkled into projects.

### `event`
**Color:** bright magenta
**Console timestamp:** off
**Use for:** Notable in-program events that are neither errors nor lifecycle — "feature X happened." A soft "look at this" without being a full success.
**Example:** `log("New high score!", "event")`

### `toast`
**Color:** bright green
**Console timestamp:** off
**Use for:** Tiny celebrations of small wins. Slightly less weighty than `success`. A toast is for "yay, that worked" — `success` is for completing real work.
**Example:** `log("🍞 First wrestler created!", "toast")`

**Tip:** When the `toast` execution mode is on, more events get auto-promoted to toast formatting. When off, this level still works — it just shows up in normal style.

### `sarcasm`
**Color:** bright white on dark gray
**Console timestamp:** off
**Use for:** Playful jabs at the user (or yourself). Only visible when the `sassy` execution mode is on, so it never accidentally ships to a user who has not opted in.
**Example:** `log("Oh good job, you were able to start the program!", "sarcasm")`

### `whisper`
**Color:** dim gray
**Console timestamp:** off
**Use for:** Asides — quiet hints or commentary that the user *can* notice but is not meant to draw attention. Often used for second-line context after a louder message.
**Example:** `log("(it has been done.)", "whisper")` after a successful action.

### `secret`
**Color:** dark gray
**Console timestamp:** off
**Use for:** Hidden lore, easter eggs, or messages only visible in specific modes. The intent is "the user might never see this, and that is fine."
**Example:** `log("You are the 1000th person to read this line.", "secret")`

### `explain`
**Color:** bright yellow on black (or black on yellow in light themes)
**Console timestamp:** off
**Transform:** uppercased when `dalek` execution mode is on
**Use for:** Step-by-step narration of what the program is doing right now. Only visible when `dalek` mode is on — pauses with "PRESS ENTER TO CONTINUE" after each one. Excellent for demos, teaching, or when you want to dramatize program flow. **Use this liberally** — it is silent in normal use, theatrical in dalek.
**Example:** `log("[EXPLAIN] LOADING USER PREFERENCES.", "explain")`

---

## Quick reference — which level to use

| Situation | Level |
|---|---|
| Normal status message | `info` |
| Diagnostic detail for me only | `debug` |
| Real work just finished | `success` |
| Small win | `toast` |
| Something unexpected, program continues | `warning` |
| Operation failed but we recover | `error` |
| Subsystem broke, partial functionality lost | `critical` |
| About to exit due to failure | `fatal` |
| Tracing what called what | `tracking` |
| Timing measurement | `performance` |
| Aggregate session stats | `analytics` |
| Auth, permissions, sensitive data | `audit` or `security` |
| DB lifecycle (not individual queries) | `database` |
| HTTP/API call lifecycle | `network` |
| Menu options | `menu` |
| Other UI text | `ui` |
| Asking the user something | `input` (via `log_input`) |
| Notable in-game event | `event` |
| Quiet aside, second-line context | `whisper` |
| Joke at the user's expense (sassy mode) | `sarcasm` |
| Easter egg | `secret` |
| Demo / teaching narration (dalek mode) | `explain` |

---

## Cheat sheet for student-planner adoption

When converting `student-planner`'s `print()` calls, this is the rough mapping:

| Current code | New level |
|---|---|
| `print("===== Main Menu =====")` | `ui` |
| `print("  1. My Info")` | `menu` |
| `input("Choose: ")` | `log_input("Choose: ")` |
| `print(f"Added assignment '{name}' (id={cur.lastrowid}).")` | `success` |
| `print(f"Recorded {pe}/{pp} = {pct:.1f}%")` | `success` |
| `print("(No outstanding assignments.)")` | `info` |
| `print(f"  (invalid format — example: 2024-10-15 23:59)")` | `warning` |
| (new) `f"Connected to {db_path}"` | `database` |
| (new) `f"Initial schema applied"` | `database` |
| (new) `f"Entering add_class_flow"` | `tracking` (for debug-mode introspection) |
| (new) `f"Loaded {n} classes from DB"` | `debug` |
| (new) `f"DSU semester registered: Fall 2024"` | `event` |

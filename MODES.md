# Modes

Modes are how callers control which log levels reach the *console*. **File output always records every level** regardless of mode — the file is the forensic record, the console is the curated view.

There are two kinds of mode:

1. **Output mode** — mutually exclusive. Pick one. Default is `normal`.
2. **Execution mode** — orthogonal flavor flag. Stack as many as you want.

---

## Output modes

| Mode | When to use | Levels visible on console |
|---|---|---|
| **normal** *(default)* | Daily use. Curated, friendly. | info, success, warning, error, critical, fatal, ui, menu, input, startup, shutdown, event, database, network |
| **debug** | Troubleshooting a problem. | normal + debug, tracking, security, performance, audit, lock |
| **verbose** | Maximum diagnostic noise. Still excludes fun-only levels. | almost everything except sarcasm, toast, whisper, secret |
| **quiet** | "Just tell me what I asked for." Hides startup/shutdown/event chatter. | info, input, warning, error, critical, fatal |
| **silent** | Pipeline / cron use. Console only speaks if something broke. | error, critical, fatal |
| **performance** | Performance benchmarking session. | performance, analytics, startup, shutdown |
| **tracking** | Following code-flow questions ("what called what?"). | tracking, debug, info |
| **secure** | Audit trail review. | security, audit, error, critical, fatal |

## Execution modes

| Mode | What it does |
|---|---|
| **dalek** | EXPLAIN messages become visible. Each one uppercases its message and pauses with "PRESS ENTER TO CONTINUE…". Excellent for demo / teaching mode. |
| **toast** | TOAST messages become visible. Useful when you want celebratory micro-events to surface in `quiet`/`silent`/`secure` modes that would otherwise hide them. |
| **sassy** | SARCASM messages become visible. The user has explicitly opted in to be roasted. |
| **dev** | Reserved for project-specific dev-only conveniences (e.g., relaxed password rules in user_auth, when that becomes a separate package). The logger does not currently react to `dev`, but consumers can. |

---

## CLI flags

The `color_logger.cli` helper adds these to your argparse:

```
--mode {normal,debug,verbose,quiet,silent,performance,tracking,secure}
--theme NAME_OR_PATH
--execution {dalek,toast,sassy,dev}   # repeatable
--debug                                # shortcut for --mode debug
--verbose                              # shortcut for --mode verbose
--no-color                             # disable ANSI even on a TTY
--log-dir PATH                         # omit to disable file logging
```

Examples:

```bash
my-app --debug --execution dalek                # debug visibility + EXPLAIN narration
my-app --mode quiet --execution toast           # quiet, but toasts still show
my-app --mode silent --log-dir /var/log/my-app  # cron-friendly with file record
```

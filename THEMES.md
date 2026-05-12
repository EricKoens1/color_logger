# Themes

10 themes ship bundled. Pick one with `init(theme=...)`, `--theme NAME`, or `set_theme(...)` at runtime.

Themes only control *colors* — every theme defines an entry for every level. A theme that wants a level "uncolored" leaves both `forecolor` and `backcolor` as empty strings.

| Theme | Vibe | Best for |
|---|---|---|
| **default** | Standard rainbow with cyan info / green success / red error — works on any background | First choice if you don't know |
| **dark** | Brighter rainbow tuned for dark terminals | Dark Konsole / iTerm |
| **light** | Muted, terminal-on-paper look | Light terminals / screenshots |
| **hacker** | Everything green-on-black, classic phosphor CRT | Vibes |
| **grayscale** | Severity by brightness, no chroma | When you need to take this seriously |
| **mono** | Pure white, no styling at all | When colors are wrong (broken terminal, accessibility, redirect to file via tee) |
| **high-contrast** | Strong fg+bg pairings on every level | Accessibility, projector demos |
| **retro** | Yellow/magenta/cyan — 1980s arcade | Wrestling-game and similar projects |
| **sunrise** | Yellows, oranges, soft red | "Morning coffee" terminal |
| **vintage** | Mostly amber-on-black | Old-terminal aesthetic |

---

## Custom themes

You can ship a theme inside your project:

```python
init(theme="/abs/path/to/my_theme.json")
```

A theme JSON must define entries for any level you want colored. Missing levels render uncolored. The schema:

```json
{
  "theme_name": "My Theme",
  "info":    {"forecolor": "cyan",       "backcolor": ""},
  "error":   {"forecolor": "bright_red", "backcolor": ""},
  ...
}
```

Color names available (from `colors.py`):

```
black, red, green, yellow, blue, magenta, cyan, white,
gray (= bright_black), bright_red, bright_green, bright_yellow,
bright_blue, bright_magenta, bright_cyan, bright_white, dim_gray
```

Backgrounds use the same names (no `dim_gray` for background — it's a foreground-only intensity modifier).

Empty string `""` = no override.

# alfadoro progress — fullscreen screen for batch jobs

`tb plan` writes dozens of calendar events and takes minutes. Instead of
scrolling lines, it streams machine-readable progress into a log file and
`alfadoro progress` renders it fullscreen until the job finishes.

```bash
alfadoro progress --log /tmp/tb-plan-AB12CD.log --title "tb plan 7"
```

Exit codes: `0` watched the job to its `END` line, `1` quit early with
`q`/`Esc`, `2` bad invocation. Quitting early never touches the worker —
the caller (tb) decides whether to stop it. A job that changed nothing
(`END` with zero failed/added/removed) closes the screen by itself.

## Log protocol (append-only, writer-owned)

One event per line, labels base64 (`base64 -w0`, survives any UTF-8):

| Line | Meaning |
|---|---|
| `TOTAL <n>` | job size (drives the bar + big percent) |
| `OK <b64>` | one unit finished (label shown, ✓ in the log tail) |
| `FAIL <b64>` | one unit failed (✗ in the tail, counted separately) |
| `END <ok> <failed> [<added> <removed>]` | job finished — screen switches to the summary state (extra counts optional, shown as-is) |
| `NOTE <b64>` | stage line shown as-is in the log tail (no counts, no mark) — lets a slow job narrate (fetching, reconciling) before `TOTAL` arrives |

Unknown lines are ignored, a missing file shows "waiting for worker…",
a truncated file is re-read from zero. The screen opens fine before
`TOTAL` arrives (shows waiting plus any `NOTE` stages), so callers enter
fullscreen first and stream the job behind it. The bar counts finished units
against `TOTAL`; the big digits show integer percent. The status line
always shows wall-clock elapsed (`⏱ M:SS`); while running it adds a live
ETA from the measured rate (`ETA ~M:SS`, hidden until the first unit
finishes), and after `END` it shows the final elapsed total.

## Keys

`q` quit · `Esc` quit. No pause: the screen only watches.

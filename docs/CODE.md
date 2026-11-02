# alfadoro code docs

One entry point, one core. The only runtime dependency is Textual.

## src/alfadoro/config.py

Env-only phase defaults (`ALFADORO_FOCUS_MIN` / `ALFADORO_BREAK_MIN`,
file `~/.config/alfadoro/.env` parsed by hand, process env wins over
file, invalid numbers fall back). No network, no secrets.

## src/alfadoro/timer.py

Pure state machine, no I/O, no clock reads: `start`, `pause`/`resume`
(idempotent), `advance(seconds)` (no-op when paused/idle, clamps at zero,
flips to `done`), `quit` (running → `quit`, finished stays `done`),
`snapshot` + `elapsed_sec`. Callers own time: the TUI ticks at 4 Hz,
tests tick by hand.

## src/alfadoro/tui.py

Textual `FullscreenTimer(total_sec, label, phase)`: one centered
auto-height stack (title, clock, state, keybinds, 60% bar) inside `Middle` —
group truly centered with 1-row gaps. `BigClock` block-font clock (2x-scaled
5x7 glyphs, tone per phase: pastel red focus / pastel green break, text
updates only when the displayed second changes, colon blinks
on even seconds), bold title label (terminals have no font scaling —
bold is the max emphasis), state carries status only
(`paused` or blank), one static help line (`q/Esc quit · s skip · space pause`).
at 4 Hz (`Center` wrappers do the centering — parent `align` does not move
auto-width children). One static help line (`q/Esc quit · s skip · space pause`);
the state line carries status only (`paused` or blank). `q`/`Esc` → exit 1,
`s` → exit 3 (skip), natural finish → exit 0. Textual repaints dirty widgets only — no
full-screen clear.

## src/alfadoro/progress.py

`ProgressScreen(log_path, title)`: tails an append-only event log at 4 Hz
(`TOTAL`/`OK`/`FAIL`/`END`, base64 labels) into a big percent (`BigClock`
reuse), bar, current line and result tail. Missing file = waiting state,
truncated file = re-read, unknown lines ignored. `END` flips to the
summary state; `q`/`Esc` exits 0 watched or 1 early. Layout: one
auto-height stack inside `Middle` (group truly centered), title / clock /
state / log+bar with 1-row gaps, log+bar in a centered 80% column, log
height budgeted as `min(50% of screen, screen - 16 rows)` so short screens
keep the bar on screen.

argparse CLI (`run`/`--version`), minutes resolve order:
CLI arg → phase default from config. `run()` returns the process exit
code from `app.return_code`.

## tests/ (headless, no tty)

`test_config` (file/env/fallback), `test_timer` (state machine),
`test_main` (arg parsing, minute resolution, exit codes via stub app),
`test_tui` (Textual `run_test` pilot: space toggles pause, `q`/`Esc`
exit 1, 1s timer exits 0). Coverage gate 80% via `pyproject.toml` addopts.

## install.sh

Idempotent: venv + `pip install -e .`, `~/.local/bin/alfadoro` shim,
`.env` from example (never overwritten), gitleaks pre-commit hook when
gitleaks exists.

## Conventions for contributors

- No code comments: names carry the meaning; prose lives in `docs/`,
  never in `#` lines.
- No hardcoded values: tunables come from args first, `ALFADORO_*` env
  defaults second; named constants only for protocol (tick, exit codes).
- `tb` contract: keep the `run` exit codes (0 finish / 1 quit / 2 usage / 3 skip) —
  `tb` chains focus → break on 0 and 3, wraps up on 1.

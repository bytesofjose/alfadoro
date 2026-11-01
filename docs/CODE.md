# alfadoro code docs

Two entry points, one core. No third-party TUI dependency beyond Textual.

## src/alfadoro/config.py

Env-only config (`ALFADORO_*`, file `~/.config/alfadoro/.env` parsed by
hand, process env wins over file, invalid numbers fall back).
No network, no secrets: host/port/minutes only.

## src/alfadoro/timer.py

Pure state machine, no I/O, no clock reads: `start`, `pause`/`resume`
(idempotent), `advance(seconds)` (no-op when paused/idle, clamps at zero,
flips to `done`), `quit` (running → `quit`, finished stays `done`),
`snapshot` + `elapsed_sec`. Callers own time: the TUI ticks at 4 Hz,
tests tick by hand.

## src/alfadoro/api.py

FastAPI app (`alfadoro.api:app`, served by `alfadoro serve` via uvicorn).
Module-level session dict keyed by client `key`; `PUT` replays stored
sessions, pause/resume/quit/delete are no-op-safe, unknown keys are 404.
Swagger descriptions live in the route decorators (API metadata, rendered
at `/docs`).

## src/alfadoro/tui.py

Textual `FullscreenTimer(total_sec, label, phase)`: `Digits` clock (text
updates only when the displayed second changes), `ProgressBar` at 4 Hz,
footer + state line with keys. `q`/`Esc` → `exit(1)`, natural finish →
`exit(0)`. Textual repaints dirty widgets only — no full-screen clear.

## src/alfadoro/__main__.py

argparse CLI (`run`/`serve`/`--version`), minutes resolve order:
CLI arg → phase default from config. `run()` returns the process exit
code from `app.return_code`.

## tests/ (headless, no tty)

`test_config` (file/env/fallback), `test_timer` (state machine),
`test_api` (FastAPI `TestClient`: replay, idempotent pause/resume,
404s, lifecycle, openapi shape), `test_tui` (Textual `run_test` pilot:
space toggles pause, `q`/`Esc` exit 1, 1s timer exits 0).
Coverage gate 80% via `pyproject.toml` addopts.

## install.sh

Idempotent: venv + `pip install -e .`, `~/.local/bin/alfadoro` shim,
`.env` from example (never overwritten), user systemd service
(`config/alfadoro.service`) enabled, gitleaks pre-commit hook when
gitleaks exists.

## Conventions for contributors

- No code comments: names carry the meaning; API prose lives in route
  descriptions and `docs/`, never in `#` lines.
- No hardcoded values: tunables come from `ALFADORO_*` env (host, port,
  minutes); named constants only for protocol (tick, exit codes).
- `tb` contract: keep the `run` exit codes (0 finish / 1 quit) — `tb`
  chains focus → break on them.

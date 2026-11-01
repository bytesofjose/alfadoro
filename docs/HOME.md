# alfadoro home — timer, API, tb wiring

> Wiki home. Install: `./install.sh`. API: [API](API.md).
> Commands: [CHEATSHEET](CHEATSHEET.md). Internals: [CODE](CODE.md).

In this page: why · two modes · keys · tb integration · reference.

## Why a standalone tool

`tb` used to shell out to `countdown-tui`: no `q` key (only Esc/Space,
verified in its 0.1.5 source) and a full-screen `Clear(All)` on every
1-second tick (visible flash). Both are structural — no flag fixes them.
alfadoro replaces the backend with a Textual UI (reactive partial
repaints, no full clear) and owns its keymap.

## Two modes, one core

Both modes share `timer.py` (pure state machine, fully tested):

- `alfadoro run [minutes] [--label ...] [--phase focus|break]` —
  fullscreen countdown in the current terminal. Big digits tick per
  second, progress bar refreshes at 4 Hz. Finish → exit 0, quit → exit 1.
- `alfadoro serve` — FastAPI daemon on `ALFADORO_HOST:ALFADORO_PORT`
  (default `127.0.0.1:8137`, user systemd service). Swagger UI at `/docs`,
  schema at `/openapi.json`. See [API](API.md).

## Keys (fullscreen)

`q` quit · `Esc` quit · `space` pause/resume. State line always shows them.

## tb integration

`tb` keeps its focus → break chaining, pings and done-or-later wrap-up;
only the countdown binary changes (`cinema_phase` calls
`alfadoro run` with the task title, same exit-code contract).
Workflows that need status without a terminal use the API
(`GET /v1/session?key=...`).

## Reference

```bash
alfadoro run 25 --label "deep work"
alfadoro run --phase break --label "break"
alfadoro serve
curl -s 127.0.0.1:8137/health
```

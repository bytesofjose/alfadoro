# alfadoro integration guide — for other apps and workflows

Two modes, pick one. Both share the exit/session contract below.

## Mode A — subprocess (terminal workflows, like `tb`)

No daemon needed. Your app shells out and branches on the exit code:

```bash
alfadoro run 25 --label "deep work"
case $? in
  0) echo "phase finished — chain the next step" ;;
  1) echo "user quit — wrap up instead" ;;
  2) echo "bad invocation — check minutes/label" ;;
esac
```

Rules: minutes resolve order is CLI arg → phase default from
`~/.config/alfadoro/.env` (`ALFADORO_FOCUS_MIN` / `ALFADORO_BREAK_MIN`).
During the block the fullscreen UI owns the keyboard
(`q`/`Esc` quit, space pauses) — your app waits, it does not read input.
tb wires it exactly this way (`cinema_phase` in `~/projects/tb/bin/tb`).

## Mode B — HTTP API (headless workflows: bars, dashboards, bots)

The daemon owns the sessions. Base URL comes from
`~/.config/alfadoro/.env` (`ALFADORO_HOST:ALFADORO_PORT`, default
`127.0.0.1:8137`) — read the env, never hardcode the port.

1. Make sure the daemon runs: `systemctl --user status alfadoro.service`
   (or `./install.sh` to install + enable it).
2. Create idempotently — your workflow run id is the key, so retries
   and double-submits are safe (same key replays the stored session,
   `created: false`, original values kept):

```bash
curl -s -X PUT 127.0.0.1:8137/v1/session \
  -H 'Content-Type: application/json' \
  -d '{"key":"myapp-run-42","minutes":25,"label":"deep work"}'
```

3. Poll when you need status without a terminal:

```bash
curl -s '127.0.0.1:8137/v1/session?key=myapp-run-42'
```

4. Control — every call is no-op-safe (pausing a paused session still
   returns 200; unknown keys return 404):

```bash
curl -s -X POST '127.0.0.1:8137/v1/session/pause?key=myapp-run-42'
curl -s -X POST '127.0.0.1:8137/v1/session/resume?key=myapp-run-42'
curl -s -X POST '127.0.0.1:8137/v1/session/quit?key=myapp-run-42'
```

5. Close what you opened: `curl -s -X DELETE
   '127.0.0.1:8137/v1/session?key=myapp-run-42'`.

Schema and live docs: `/openapi.json` and `/docs`. Paths are versioned
(`/v1/`) — pin the version you tested against.

## Contract both modes share

- Finish means the countdown hit zero (`phase: done`, subprocess exit 0).
- Quit is explicit and sticky: a quit session stays `quit`, a finished
  one stays `done` — quitting never rewrites a finish.
- Minutes validate to 1–180; out-of-range is rejected before anything starts.
- `run` and `serve` own separate timer state today: the fullscreen UI
  does not read daemon sessions. If your workflow needs the fullscreen
  UI driven by API state (e.g. a bot starts the visible timer), that is
  a feature request, not a hidden flag.

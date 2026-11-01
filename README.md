# alfadoro — standalone pomodoro timer with an idempotent API

Textual fullscreen countdown + a local REST API so workflows (like `tb`)
can drive pomodoros programmatically instead of shelling out to a
third-party TUI.

```bash
alfadoro run 25 --label "deep work"   # fullscreen: q/Esc quits, space pauses
alfadoro serve                        # API on 127.0.0.1:8137, swagger at /docs
```

Exit contract (same as the old backend, so `tb` chains unchanged):
finish the countdown → exit 0, quit early → exit 1.

Wiki (also in `docs/`, rendered by Forgejo):

| Page | Topics |
|---|---|
| [HOME](docs/HOME.md) | modes, keys, tb integration |
| [API](docs/API.md) | endpoints, idempotency, swagger |
| [INTEGRATION](docs/INTEGRATION.md) | subprocess + API modes for other apps |
| [CHEATSHEET](docs/CHEATSHEET.md) | CLI, curl, service |
| [CODE](docs/CODE.md) | modules, tests, conventions |

Install (one step, idempotent):

```bash
./install.sh
```

Config lives in `~/.config/alfadoro/.env` (never committed, see
`config/env.example`): host, port, default focus/break minutes.

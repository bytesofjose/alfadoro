# alfadoro — standalone pomodoro fullscreen timer

Textual fullscreen countdown driven entirely by CLI args — no daemon,
no API, no state files. Workflows (like `tb`) shell out and branch on
the exit code.

```bash
alfadoro run 25 --label "deep work"   # fullscreen: q/Esc quits, space pauses
alfadoro progress --log plan.log --title "tb plan 7"   # fullscreen progress for batch jobs
```

Exit contract (so `tb` chains unchanged):
finish the countdown → exit 0, quit early → exit 1, bad args → exit 2.

Docs (also in `docs/`, rendered by Forgejo):

| Page | Topics |
|---|---|
| [HOME](docs/HOME.md) | why, keys, tb wiring |
| [PROGRESS](docs/PROGRESS.md) | batch-job progress screen protocol |
| [INTEGRATION](docs/INTEGRATION.md) | args contract for other apps |
| [CHEATSHEET](docs/CHEATSHEET.md) | CLI, test, install |
| [CODE](docs/CODE.md) | modules, tests, conventions |

Install (one step, idempotent):

```bash
./install.sh
```

Phase defaults live in `~/.config/alfadoro/.env` (never committed, see
`config/env.example`): focus/break minutes. Explicit CLI args always win.

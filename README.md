# alfadoro — fullscreen Pomodoro timers for `tb`

CI: `.forgejo/workflows/ci.yaml` runs on PR and `main` (Python 3.12, coverage gate 80).

```sh
alfadoro run 25 --label "deep work"   # q/Esc quits, space pauses
```

`run` is the timer `tb` shells out to on every box. If the trigger line says
`s`, a beep test runs at the end; otherwise the final seconds stay silent.
`tb` reads the exit code: finish 0, quit 1, usage error 2, skip 3 (`-s`).

```sh
alfadoro run 25 --label "deep work"   # focus block, exit 0 on finish
alfadoro run --phase break --label rest  # break block (default 5m from .env)
alfadoro progress --log plan.log --title "tb plan 7"  # batch-job screen
alfadoro done --title "done" --message "box over"     # end-of-phase ping
alfadoro --version
ALFADORO_FOCUS_MIN=50 alfadoro run --label sprint   # one-off override, .env untouched
```

## Install

```sh
./install.sh --yes                      # non-interactive reinstall
.venv/bin/python -m pip install pytest pytest-cov   # test deps (once per clone)
.venv/bin/python -m pytest              # 99% coverage, gate fails under 80%
```

`install.sh` creates `.venv`, installs the package editable, drops a shim at
`~/.local/bin/alfadoro`, seeds `~/.config/alfadoro/.env`, and adds a gitleaks
hook. Re-running keeps your existing `.env`; a missing `config/env.example`
with no existing `.env` fails loud instead of copying nothing.

## Exit codes (`run`)

- `0` finished the block
- `1` quit (`q`/Esc)
- `2` usage error (e.g. non-positive minutes)
- `3` skipped phase (`s`)

On finish, quit, or skip the timer writes its end state to
`~/.cache/alfadoro/state.json` (label, phase, seconds left), which `pw-tui`
reads for the cinema overlay.

## Docs

- `docs/HOME.md` — map + install + keybinding diagram
- `docs/CHEATSHEET.md` — one-line recipes (q, space, s)
- `docs/CODE.md` — module map + exit-code table
- `docs/INTEGRATION.md` — `tb` wiring (`run`, `progress`, `cinema`)
- `docs/TESTS.md` — 28 tests / 94% coverage map
- Backlog: [alfadoro backlog board](https://github.com/users/bytesofjose/projects/4) (source of truth, per-issue)

## Definition of done (MVP)

The MVP ships when: tree clean, LICENSE plus community files present,
install idempotent with loud failures, CI green on PR and main with coverage
80 enforced, this README lets a stranger install and run, tag `v0.1.0` pushed
to the public repo, fresh-clone install proven.

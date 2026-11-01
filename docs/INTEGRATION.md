# alfadoro integration guide — for other apps and workflows

One mode: your app shells out, alfadoro owns the fullscreen block, and
the exit code tells you what happened. No daemon, no ports, no client
library.

## The call

```bash
alfadoro run 25 --label "deep work"
case $? in
  0) echo "phase finished — chain the next step" ;;
  1) echo "user quit — wrap up instead" ;;
  2) echo "bad invocation — check minutes/label" ;;
esac
```

Minutes resolve order: CLI arg wins, then the phase default from
`~/.config/alfadoro/.env` (`ALFADORO_FOCUS_MIN` / `ALFADORO_BREAK_MIN`).
`--phase break` picks the break default when minutes are omitted.
During the block the fullscreen UI owns the keyboard (`q`/`Esc` quit,
space pauses) — the parent waits, it does not read input.
tb wires it exactly this way (`cinema_phase` in `~/projects/tb/bin/tb`).

## The contract

- Finish means the countdown hit zero (exit 0). Quit is explicit
  (exit 1) and never rewrites a finish.
- Minutes validate to positive; zero or negative prints a hint and exits 2.
- Every run is independent: no sessions, no keys, no state files, so
  retries and double-submits are inherently safe.

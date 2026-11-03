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
`s` skips the phase with exit 3, space pauses) — the parent waits, it does
not read input. tb wires it exactly this way (`cinema_phase` in
`~/projects/tb/bin/tb`): finish and skip both chain to the next phase,
quit goes to the wrap-up instead.

## Phase-end notice

```bash
alfadoro done --title "tb fullscreen" --message "focus finished — deep work"
```

Fullscreen blurred takeover on Hyprland (quickshell overlay: dim + big
title, click/Esc dismisses, `--timeout 30` auto-dismisses, `0` stays),
critical `notify-send` on other desktops, plain print when neither exists.
`--wait` blocks until dismissed (overlay failure falls back to notify);
`--timeout 0` stays until dismissed; default spawns detached so the caller
decides when to chain. tb passes `--wait --timeout 0` blocking, so its break
starts only after the focus notice is dismissed, with the finish sound looped
until then (quit/skip phases never ping, so they never loop).
`ALFADORO_OVERLAY=1` forces the overlay, `=0` forces the fallback.
tb pings it this way on every finished phase (`cinema_ping` in
`~/projects/tb/bin/tb`).

## The contract

- Finish means the countdown hit zero (exit 0). Quit is explicit
  (exit 1) and never rewrites a finish. Skip (`s`, exit 3) ends the phase
  early so the caller can chain the next one without the finish fanfare.
- Minutes validate to positive; zero or negative prints a hint and exits 2.
- Every run is independent: no sessions, no keys, no state files, so
  retries and double-submits are inherently safe.

# alfadoro home — timer, keys, tb wiring

> Wiki home. Install: `./install.sh`. Integrate: [INTEGRATION](INTEGRATION.md).
> Commands: [CHEATSHEET](CHEATSHEET.md). Internals: [CODE](CODE.md).

In this page: why · the tool · keys · tb integration · reference.

## Why a standalone tool

`tb` used to shell out to `countdown-tui`: no `q` key (only Esc/Space,
verified in its 0.1.5 source) and a full-screen `Clear(All)` on every
1-second tick (visible flash). Both are structural — no flag fixes them.
alfadoro replaces the backend with a Textual UI (reactive partial
repaints, no full clear) and owns its keymap.

## The tool

- `alfadoro run [minutes] [--label ...] [--phase focus|break]` —
  fullscreen countdown in the current terminal. Big digits tick per
  second, progress bar refreshes at 4 Hz. Finish → exit 0, quit → exit 1.
- `alfadoro progress --log FILE --title TEXT` — fullscreen progress
  screen for batch jobs (see [PROGRESS](PROGRESS.md)): tails an
  append-only event log, big percent + bar + result tail. `END` → exit 0
  on close, early quit → exit 1.
- No daemon, no API, no state files: everything the tool does is
  reachable through args (minutes/label/phase), with phase lengths
  defaulting from `~/.config/alfadoro/.env`.

## Keys (fullscreen)

`q` quit · `Esc` quit · `space` pause/resume. The state line shows them.

## tb integration

`tb` keeps its focus → break chaining, pings and done-or-later wrap-up;
only the countdown binary changed (`cinema_phase` calls
`alfadoro run` with the task title, same exit-code contract).

## Reference

```bash
alfadoro run 25 --label "deep work"
alfadoro run --phase break --label "break"
alfadoro --version
```

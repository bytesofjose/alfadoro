# alfadoro cheatsheet

```bash
alfadoro run 25 --label "deep work"      # focus block, exit 0 on finish
alfadoro run --phase break --label rest # break block (default 5m from .env)
alfadoro progress --log plan.log --title "tb plan 7"  # batch-job screen
alfadoro --version
ALFADORO_FOCUS_MIN=50 alfadoro run --label sprint   # one-off override, .env untouched
```

```bash
.venv/bin/python -m pytest              # suite + 80% coverage gate
./install.sh --yes                      # non-interactive reinstall
```

Env file `~/.config/alfadoro/.env` (from `config/env.example`, never
committed): `ALFADORO_FOCUS_MIN=25 ALFADORO_BREAK_MIN=5`.

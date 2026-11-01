# alfadoro cheatsheet

```bash
alfadoro run 25 --label "deep work"      # focus block, exit 0 on finish
alfadoro run --phase break --label rest # break block (default 5m from .env)
alfadoro serve                          # API daemon (systemd: alfadoro.service)
alfadoro --version
ALFADORO_PORT=8137 alfadoro serve       # one-off override, .env untouched
```

```bash
curl -s 127.0.0.1:8137/health
curl -s '127.0.0.1:8137/v1/session?key=tb-255'
```

```bash
.venv/bin/python -m pytest              # suite + 80% coverage gate
./install.sh --yes                      # non-interactive reinstall
systemctl --user status alfadoro.service
journalctl --user -u alfadoro.service -n 30
```

Env file `~/.config/alfadoro/.env` (from `config/env.example`, never
committed): `ALFADORO_HOST=127.0.0.1 ALFADORO_PORT=8137
ALFADORO_FOCUS_MIN=25 ALFADORO_BREAK_MIN=5`.

#!/usr/bin/env bash
set -euo pipefail
YES=0
[ "${1:-}" = "--yes" ] && YES=1
REPO="$(cd "$(dirname "$0")" && pwd)"
BIN="$HOME/.local/bin"
CFG_ENV_DIR="$HOME/.config/alfadoro"
CFG_ENV="$CFG_ENV_DIR/.env"

have() { command -v "$1" >/dev/null 2>&1; }

ask() {
  local prompt="$1" default="$2" ans
  if [ "$YES" = "1" ] || [ ! -t 0 ]; then echo "$default"; return 0; fi
  printf '%s [%s]: ' "$prompt" "$default" >/dev/tty
  read -r ans </dev/tty 2>/dev/null || true
  [ "$ans" != "" ] && echo "$ans" || echo "$default"
}

fail() { echo "alfadoro: $*" >&2; exit 1; }

have python3 || fail "python3 missing — install it, then re-run"
[ -d "$REPO/.venv" ] || python3 -m venv "$REPO/.venv"
"$REPO/.venv/bin/pip" install -q -e "$REPO"

mkdir -p "$BIN"
cat > "$BIN/alfadoro" <<SHIM
#!/usr/bin/env bash
exec "$REPO/.venv/bin/python" -m alfadoro "\$@"
SHIM
chmod 755 "$BIN/alfadoro"

mkdir -p "$CFG_ENV_DIR"
if [ -f "$CFG_ENV" ]; then
  echo "alfadoro already installed — keep existing $CFG_ENV (tune ALFADORO_* there, see config/env.example)"
elif [ ! -f "$REPO/config/env.example" ]; then
  echo "error: $REPO/config/env.example is missing and no existing $CFG_ENV exists — cannot install" >&2
  exit 1
else
  cp "$REPO/config/env.example" "$CFG_ENV"
  chmod 600 "$CFG_ENV"
  echo "wrote $CFG_ENV (private, never committed)"
fi

HOOK="$REPO/.git/hooks/pre-commit"
if have gitleaks && [ ! -f "$HOOK" ]; then
  cat > "$HOOK" <<'HOOK'
#!/usr/bin/env bash
gitleaks protect --staged --config .gitleaks.toml
HOOK
  chmod 755 "$HOOK"
  echo "gitleaks pre-commit hook installed"
fi

echo "alfadoro ready — first steps:"
echo '  run:    alfadoro run 25 --label "deep work"   (q/Esc quits, space pauses)'
echo '  test:   .venv/bin/python -m pytest'
echo '  docs:   README.md + docs/'

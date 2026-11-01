import os
from dataclasses import dataclass


DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8137
DEFAULT_FOCUS_MIN = 25
DEFAULT_BREAK_MIN = 5


def default_env_file():
    return os.path.join(os.path.expanduser("~"), ".config", "alfadoro", ".env")


def parse_env_file(path):
    values = {}
    try:
        handle = open(path, "r", encoding="utf-8")
    except OSError:
        return values
    with handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            name, _, value = line.partition("=")
            name = name.strip()
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ("\"", "'"):
                value = value[1:-1]
            if name:
                values[name] = value
    return values


def coerce_int(raw, fallback):
    try:
        return int(str(raw).strip())
    except (TypeError, ValueError, AttributeError):
        return fallback


@dataclass(frozen=True)
class AlfadoroConfig:
    host: str = DEFAULT_HOST
    port: int = DEFAULT_PORT
    focus_min: int = DEFAULT_FOCUS_MIN
    break_min: int = DEFAULT_BREAK_MIN


def load_config(env=None, env_file=None):
    source = dict(os.environ) if env is None else dict(env)
    explicit_file = env_file if env_file is not None else source.get("ALFADORO_ENV")
    file_values = parse_env_file(explicit_file or default_env_file())
    merged = dict(file_values)
    for name, value in source.items():
        if name.startswith("ALFADORO_"):
            merged[name] = value
    host = merged.get("ALFADORO_HOST", DEFAULT_HOST) or DEFAULT_HOST
    return AlfadoroConfig(
        host=host,
        port=coerce_int(merged.get("ALFADORO_PORT", DEFAULT_PORT), DEFAULT_PORT),
        focus_min=coerce_int(merged.get("ALFADORO_FOCUS_MIN", DEFAULT_FOCUS_MIN), DEFAULT_FOCUS_MIN),
        break_min=coerce_int(merged.get("ALFADORO_BREAK_MIN", DEFAULT_BREAK_MIN), DEFAULT_BREAK_MIN),
    )

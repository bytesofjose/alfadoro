from alfadoro.config import (
    DEFAULT_BREAK_MIN,
    DEFAULT_FOCUS_MIN,
    DEFAULT_HOST,
    DEFAULT_PORT,
    coerce_int,
    load_config,
    parse_env_file,
)


def test_defaults_without_env():
    config = load_config(env={})
    assert config.host == DEFAULT_HOST
    assert config.port == DEFAULT_PORT
    assert config.focus_min == DEFAULT_FOCUS_MIN
    assert config.break_min == DEFAULT_BREAK_MIN


def test_real_env_wins_over_file(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("ALFADORO_PORT=9999\nALFADORO_FOCUS_MIN=50\n")
    config = load_config(env={}, env_file=str(env_file))
    assert config.port == 9999
    assert config.focus_min == 50


def test_process_env_overrides_file(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("ALFADORO_PORT=9999\n")
    config = load_config(env={"ALFADORO_PORT": "8137"}, env_file=str(env_file))
    assert config.port == 8137


def test_invalid_numbers_fall_back():
    assert coerce_int("abc", 25) == 25
    assert coerce_int("", 25) == 25
    assert coerce_int(None, 25) == 25
    config = load_config(env={"ALFADORO_PORT": "nope"})
    assert config.port == DEFAULT_PORT


def test_missing_file_is_empty(tmp_path):
    assert parse_env_file(str(tmp_path / "absent")) == {}


def test_quoted_values_unwrapped(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text('ALFADORO_HOST="127.0.0.1"\n')
    assert parse_env_file(str(env_file)) == {"ALFADORO_HOST": "127.0.0.1"}


def test_blanks_comments_and_garbage_skipped(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("\n# note\nno-equals-here\n=nameless\nALFADORO_PORT=8137\n")
    assert parse_env_file(str(env_file)) == {"ALFADORO_PORT": "8137"}

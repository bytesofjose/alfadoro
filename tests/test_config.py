from alfadoro.config import (
    DEFAULT_BREAK_MIN,
    DEFAULT_FOCUS_MIN,
    coerce_int,
    load_config,
    parse_env_file,
)


def test_defaults_without_env():
    config = load_config(env={})
    assert config.focus_min == DEFAULT_FOCUS_MIN
    assert config.break_min == DEFAULT_BREAK_MIN


def test_real_env_wins_over_file(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("ALFADORO_FOCUS_MIN=50\n")
    config = load_config(env={}, env_file=str(env_file))
    assert config.focus_min == 50


def test_process_env_overrides_file(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("ALFADORO_FOCUS_MIN=99\n")
    config = load_config(env={"ALFADORO_FOCUS_MIN": "50"}, env_file=str(env_file))
    assert config.focus_min == 50


def test_invalid_numbers_fall_back():
    assert coerce_int("abc", 25) == 25
    assert coerce_int("", 25) == 25
    assert coerce_int(None, 25) == 25
    config = load_config(env={"ALFADORO_FOCUS_MIN": "nope"})
    assert config.focus_min == DEFAULT_FOCUS_MIN


def test_missing_file_is_empty(tmp_path):
    assert parse_env_file(str(tmp_path / "absent")) == {}


def test_quoted_values_unwrapped(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text('ALFADORO_FOCUS_MIN="50"\n')
    assert parse_env_file(str(env_file)) == {"ALFADORO_FOCUS_MIN": "50"}


def test_blanks_comments_and_garbage_skipped(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("\n# note\nno-equals-here\n=nameless\nALFADORO_FOCUS_MIN=50\n")
    assert parse_env_file(str(env_file)) == {"ALFADORO_FOCUS_MIN": "50"}

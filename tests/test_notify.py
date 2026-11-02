import subprocess

from alfadoro import __main__
from alfadoro.notify import (
    EXIT_DELIVERED,
    EXIT_USAGE,
    overlay_available,
    overlay_env,
    qml_path,
    run_done,
    run_fallback_notify,
    run_overlay,
)


def make_args(title="t", message="m", timeout=30, wait=False):
    return __main__.build_parser().parse_args(
        ["done", "--title", title, "--message", message, "--timeout", str(timeout)]
        + (["--wait"] if wait else [])
    )


def test_qml_overlay_declares_fullscreen_layer():
    text = open(qml_path(), encoding="utf-8").read()
    assert "PanelWindow" in text
    assert "WlrLayershell.Overlay" in text
    assert "ALFADORO_DONE_TITLE" in text
    assert "ALFADORO_DONE_MESSAGE" in text
    assert "ALFADORO_DONE_TIMEOUT" in text


def test_overlay_needs_quickshell_and_compositor(monkeypatch):
    monkeypatch.setattr("alfadoro.notify.shutil.which", lambda name: None)
    assert overlay_available({}) is False
    monkeypatch.setattr("alfadoro.notify.shutil.which", lambda name: "/usr/bin/quickshell")
    assert overlay_available({}) is False
    assert overlay_available({"WAYLAND_DISPLAY": "wayland-1"}) is True
    assert overlay_available({"HYPRLAND_INSTANCE_SIGNATURE": "abc"}) is True


def test_overlay_env_override_wins(monkeypatch):
    monkeypatch.setattr("alfadoro.notify.shutil.which", lambda name: None)
    assert overlay_available({"ALFADORO_OVERLAY": "1"}) is False
    monkeypatch.setattr("alfadoro.notify.shutil.which", lambda name: "/usr/bin/quickshell")
    assert overlay_available({"ALFADORO_OVERLAY": "1"}) is True
    assert overlay_available({"ALFADORO_OVERLAY": "0", "HYPRLAND_INSTANCE_SIGNATURE": "x"}) is False


def test_overlay_env_carries_title_message_timeout():
    assert overlay_env("t", "m", 30) == {
        "ALFADORO_DONE_TITLE": "t",
        "ALFADORO_DONE_MESSAGE": "m",
        "ALFADORO_DONE_TIMEOUT": "30",
    }


def test_run_overlay_detached_spawns_quickshell(monkeypatch):
    seen = {}

    class StubPopen:
        def __init__(self, cmd, **kwargs):
            seen["cmd"] = cmd
            seen["env_title"] = kwargs["env"]["ALFADORO_DONE_TITLE"]
            seen["new_session"] = kwargs["start_new_session"]

    monkeypatch.setattr(subprocess, "Popen", StubPopen)
    assert run_overlay("t", "m", 30, False) == EXIT_DELIVERED
    assert seen["cmd"][:2] == ["quickshell", "-p"]
    assert seen["cmd"][2].endswith("done.qml")
    assert seen["env_title"] == "t"
    assert seen["new_session"] is True


def test_run_overlay_wait_returns_process_code(monkeypatch):
    seen = {}

    class StubCompleted:
        returncode = 3

    def fake_run(cmd, env):
        seen["cmd"] = cmd
        seen["env_timeout"] = env["ALFADORO_DONE_TIMEOUT"]
        return StubCompleted()

    monkeypatch.setattr(subprocess, "run", fake_run)
    assert run_overlay("t", "m", 9, True) == 3
    assert seen["cmd"][:2] == ["quickshell", "-p"]
    assert seen["env_timeout"] == "9"


def test_fallback_notify_builds_critical_notification(monkeypatch):
    seen = {}

    class StubCompleted:
        returncode = 0

    def fake_run(cmd):
        seen["cmd"] = cmd
        return StubCompleted()

    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setattr("alfadoro.notify.shutil.which", lambda name: "/usr/bin/notify-send")
    assert run_fallback_notify("t", "m", 30) == 0
    assert seen["cmd"][:5] == ["notify-send", "--app-name", "alfadoro", "--urgency", "critical"]
    assert "--expire-time" in seen["cmd"]


def test_fallback_notify_prints_when_no_daemon_client(monkeypatch, capsys):
    monkeypatch.setattr("alfadoro.notify.shutil.which", lambda name: None)
    assert run_fallback_notify("t", "m", 30) == EXIT_DELIVERED
    assert "t: m" in capsys.readouterr().out


def test_run_done_rejects_negative_timeout(capsys):
    assert run_done(make_args(timeout=-1)) == EXIT_USAGE
    assert "timeout" in capsys.readouterr().out


def test_run_done_uses_overlay_when_available(monkeypatch):
    monkeypatch.setattr("alfadoro.notify.overlay_available", lambda: True)
    monkeypatch.setattr("alfadoro.notify.run_overlay", lambda *a: EXIT_DELIVERED)
    assert run_done(make_args()) == EXIT_DELIVERED


def test_run_done_wait_returns_when_overlay_succeeds(monkeypatch):
    monkeypatch.setattr("alfadoro.notify.overlay_available", lambda: True)
    monkeypatch.setattr("alfadoro.notify.run_overlay", lambda *a: EXIT_DELIVERED)
    assert run_done(make_args(wait=True)) == EXIT_DELIVERED


def test_run_done_wait_falls_back_when_overlay_fails(monkeypatch):
    monkeypatch.setattr("alfadoro.notify.overlay_available", lambda: True)
    monkeypatch.setattr("alfadoro.notify.run_overlay", lambda *a: 1)
    monkeypatch.setattr("alfadoro.notify.run_fallback_notify", lambda *a: EXIT_DELIVERED)
    assert run_done(make_args(wait=True)) == EXIT_DELIVERED


def test_run_done_uses_fallback_without_compositor(monkeypatch):
    monkeypatch.setattr("alfadoro.notify.overlay_available", lambda: False)
    monkeypatch.setattr("alfadoro.notify.run_fallback_notify", lambda *a: EXIT_DELIVERED)
    assert run_done(make_args()) == EXIT_DELIVERED


def test_main_routes_done_command(monkeypatch):
    monkeypatch.setattr("alfadoro.notify.run_done", lambda args: EXIT_DELIVERED)
    assert __main__.main(["done", "--title", "t", "--message", "m"]) == EXIT_DELIVERED

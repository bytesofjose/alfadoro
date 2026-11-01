from alfadoro import __main__
from alfadoro.config import AlfadoroConfig


def test_version_flag(capsys):
    assert __main__.main(["--version"]) == 0
    assert capsys.readouterr().out.strip() != ""


def test_no_command_prints_usage():
    assert __main__.main([]) == 2


def test_invalid_minutes_rejected(capsys):
    assert __main__.main(["run", "0"]) == 2
    assert "positive" in capsys.readouterr().out


def test_resolve_minutes_prefers_cli():
    config = AlfadoroConfig()
    assert __main__.resolve_minutes(__main__.build_parser().parse_args(["run", "50"]), config) == 50


def test_resolve_minutes_falls_back_to_phase_default():
    config = AlfadoroConfig(focus_min=25, break_min=5)
    assert __main__.resolve_minutes(__main__.build_parser().parse_args(["run"]), config) == 25
    assert __main__.resolve_minutes(__main__.build_parser().parse_args(["run", "--phase", "break"]), config) == 5


def test_run_returns_app_code(monkeypatch):
    seen = {}

    class StubApp:
        def __init__(self, total_sec, label, phase):
            seen["args"] = (total_sec, label, phase)
            self.return_code = 0

        def run(self):
            seen["ran"] = True

    import alfadoro.tui

    monkeypatch.setattr(alfadoro.tui, "FullscreenTimer", StubApp)
    assert __main__.main(["run", "25", "--label", "demo"]) == 0
    assert seen == {"args": (1500, "demo", "focus"), "ran": True}


def test_run_propagates_quit_code(monkeypatch):
    class StubApp:
        def __init__(self, *args):
            self.return_code = 1

        def run(self):
            pass

    import alfadoro.tui

    monkeypatch.setattr(alfadoro.tui, "FullscreenTimer", StubApp)
    assert __main__.main(["run", "25"]) == 1


def test_serve_starts_uvicorn(monkeypatch):
    seen = {}

    def fake_run(target, host=None, port=None, log_level=None):
        seen["target"] = target

    import uvicorn

    monkeypatch.setattr(uvicorn, "run", fake_run)
    assert __main__.main(["serve"]) == 0
    assert seen == {"target": "alfadoro.api:app"}

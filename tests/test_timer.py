from alfadoro.timer import Phase, PomodoroTimer


def test_start_snapshot():
    timer = PomodoroTimer()
    snapshot = timer.start(1500, Phase.FOCUS, "demo")
    assert snapshot == {
        "phase": "focus",
        "total_sec": 1500,
        "remaining_sec": 1500,
        "paused": False,
        "label": "demo",
    }


def test_advance_reaches_done():
    timer = PomodoroTimer()
    timer.start(2, Phase.FOCUS)
    timer.advance(1)
    assert timer.remaining_sec == 1
    snapshot = timer.advance(1)
    assert snapshot["phase"] == "done"
    assert snapshot["paused"] is False


def test_advance_past_zero_clamps():
    timer = PomodoroTimer()
    timer.start(1, Phase.BREAK)
    snapshot = timer.advance(99)
    assert snapshot["remaining_sec"] == 0
    assert snapshot["phase"] == "done"


def test_pause_is_idempotent():
    timer = PomodoroTimer()
    timer.start(100, Phase.FOCUS)
    timer.pause()
    timer.pause()
    assert timer.paused is True
    timer.advance(10)
    assert timer.remaining_sec == 100


def test_resume_is_idempotent():
    timer = PomodoroTimer()
    timer.start(100, Phase.FOCUS)
    timer.resume()
    timer.pause()
    timer.resume()
    timer.resume()
    assert timer.paused is False


def test_pause_idle_is_noop():
    timer = PomodoroTimer()
    snapshot = timer.pause()
    assert snapshot["phase"] == "idle"
    assert snapshot["paused"] is False


def test_quit_running_timer():
    timer = PomodoroTimer()
    timer.start(100, Phase.FOCUS)
    snapshot = timer.quit()
    assert snapshot["phase"] == "quit"


def test_quit_finished_keeps_done():
    timer = PomodoroTimer()
    timer.start(1, Phase.FOCUS)
    timer.advance(1)
    snapshot = timer.quit()
    assert snapshot["phase"] == "done"


def test_elapsed_tracks_progress():
    timer = PomodoroTimer()
    timer.start(100, Phase.FOCUS)
    timer.advance(30)
    assert timer.elapsed_sec() == 30


def test_dump_state_roundtrips_pause_aware_remaining(tmp_path, monkeypatch):
    import json

    from alfadoro.timer import dump_state, state_path

    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
    timer = PomodoroTimer()
    timer.start(1500, Phase.FOCUS, "demo")
    timer.advance(600)
    timer.pause()
    timer.advance(600)
    dump_state(timer.label, timer.phase, timer.remaining_sec, timer.total_sec, "quit")
    payload = json.loads(open(state_path()).read())
    assert payload["label"] == "demo"
    assert payload["phase"] == "focus"
    assert payload["remaining_sec"] == 900
    assert payload["ended"] == "quit"

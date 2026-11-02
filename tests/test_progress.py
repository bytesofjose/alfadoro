import asyncio
import base64
import tempfile
from pathlib import Path

from alfadoro.progress import EXIT_EARLY, EXIT_WATCHED, ProgressScreen, decode_label, estimate_remaining, format_clock
from alfadoro.tui import BigClock, render_big


def encode(text):
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def test_decode_label_round_trip():
    assert decode_label(encode("Fix bug #12 — café")) == "Fix bug #12 — café"


def test_decode_label_falls_back():
    assert decode_label("!!!not-base64!!!") == "!!!not-base64!!!"


def test_percent_glyph_geometry():
    lines = render_big("75%", True).split("\n")
    assert len(lines) == 7
    assert all(len(line) == len(lines[0]) for line in lines)


def test_progress_shows_note_lines_without_counts():
    from textual.widgets import Log

    async def scenario(tmp):
        log = tmp / "plan.log"
        note = base64.b64encode("fetching calendar…".encode()).decode()
        log.write_text(f"NOTE {note}\nTOTAL 2\n")
        app = ProgressScreen(str(log), "demo plan")
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.5)
            assert app.done == 0
            assert app.total == 2
            assert [str(line) for line in app.query_one("#progress-log", Log).lines] == ["fetching calendar…"]
            await pilot.press("q")
        assert app.return_code == EXIT_EARLY

    with tempfile.TemporaryDirectory() as raw:
        asyncio.run(scenario(Path(raw)))


def test_progress_auto_closes_when_nothing_changed():
    async def scenario(tmp):
        log = tmp / "plan.log"
        log.write_text("TOTAL 2\nEND 0 0 0 0\n")
        app = ProgressScreen(str(log), "demo plan")
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.6)
            assert app.finished is True
        assert app.return_code == EXIT_WATCHED

    with tempfile.TemporaryDirectory() as raw:
        asyncio.run(scenario(Path(raw)))


def test_progress_stays_open_when_work_happened():
    async def scenario(tmp):
        log = tmp / "plan.log"
        log.write_text(f"TOTAL 1\nOK {encode('x')}\nEND 1 0 1 0\n")
        app = ProgressScreen(str(log), "demo plan")
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.6)
            assert app.finished is True
            assert app.return_code is None
            await pilot.press("q")
        assert app.return_code == EXIT_WATCHED

    with tempfile.TemporaryDirectory() as raw:
        asyncio.run(scenario(Path(raw)))


def test_progress_counts_and_exits_zero():
    async def scenario(tmp):
        log = tmp / "plan.log"
        log.write_text(f"TOTAL 2\nOK {encode('first')}\nFAIL {encode('second')}\nEND 1 1\n")
        app = ProgressScreen(str(log), "demo plan")
        async with app.run_test() as pilot:
            await pilot.pause(0.5)
            assert app.done == 2
            assert app.failed == 1
            assert app.finished is True
            await pilot.press("q")
        assert app.return_code == EXIT_WATCHED

    with tempfile.TemporaryDirectory() as raw:
        asyncio.run(scenario(Path(raw)))


def test_progress_quit_early_exits_one():
    async def scenario(tmp):
        log = tmp / "plan.log"
        log.write_text("TOTAL 9\n")
        app = ProgressScreen(str(log), "demo plan")
        async with app.run_test() as pilot:
            await pilot.pause(0.4)
            assert app.finished is False
            await pilot.press("q")
        assert app.return_code == EXIT_EARLY

    with tempfile.TemporaryDirectory() as raw:
        asyncio.run(scenario(Path(raw)))


def test_progress_counts_lines_written_while_running():
    async def scenario(tmp):
        log = tmp / "plan.log"
        log.write_text("TOTAL 2\n")
        app = ProgressScreen(str(log), "demo plan")
        async with app.run_test() as pilot:
            await pilot.pause(0.4)
            assert app.done == 0
            with open(log, "a", encoding="utf-8") as handle:
                handle.write(f"OK {encode('late task')}\n")
            await pilot.pause(0.5)
            assert app.done == 1
            assert app.current == "late task"
            await pilot.press("q")

    with tempfile.TemporaryDirectory() as raw:
        asyncio.run(scenario(Path(raw)))


def test_progress_tolerates_missing_and_garbage_log():
    async def scenario(tmp):
        log = tmp / "plan.log"
        app = ProgressScreen(str(log), "demo plan")
        async with app.run_test() as pilot:
            await pilot.pause(0.4)
            assert app.total == 0
            log.write_text("\nTOTAL plenty\nTOTAL 4\nUNKNOWN noise\n")
            await pilot.pause(0.5)
            assert app.total == 4
            await pilot.press("q")
        assert app.return_code == EXIT_EARLY

    with tempfile.TemporaryDirectory() as raw:
        asyncio.run(scenario(Path(raw)))


def test_progress_rereads_truncated_log():
    async def scenario(tmp):
        log = tmp / "plan.log"
        log.write_text("TOTAL 2\n")
        app = ProgressScreen(str(log), "demo plan")
        async with app.run_test() as pilot:
            await pilot.pause(0.4)
            assert app.total == 2
            with open(log, "a", encoding="utf-8") as handle:
                handle.write("OK cGFkZGluZyB0byBtYWtlIHRoaXMgbG9uZ2VyIHRoYW4gdGhlIG5leHQ=\n")
            await pilot.pause(0.4)
            assert app.done == 1
            log.write_text("TOTAL 5\n")
            await pilot.pause(0.5)
            assert app.total == 5
            await pilot.press("q")

    with tempfile.TemporaryDirectory() as raw:
        asyncio.run(scenario(Path(raw)))


def test_progress_layout_centers_log_and_bar():
    from textual.widgets import Label, Log, ProgressBar

    async def scenario(tmp):
        log = tmp / "plan.log"
        log.write_text("TOTAL 2\nOK Zm9v\n")
        app = ProgressScreen(str(log), "demo plan")
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.5)
            title = app.query_one("#progress-title", Label)
            log_widget = app.query_one("#progress-log", Log)
            bar = app.query_one("#progress-bar", ProgressBar)
            clock = app.query_one("#progress-percent", BigClock)
            assert (log_widget.region.x, log_widget.region.width) == (10, 80)
            assert log_widget.region.height == 14
            assert (bar.region.x, bar.region.width) == (10, 80)
            clock = app.query_one("#progress-percent", BigClock)
            inner_bar = app.query_one("Bar")
            assert inner_bar.region.x == bar.region.x
            assert inner_bar.region.width > bar.region.width * 0.8
            assert clock.region.x == (100 - clock.region.width) // 2
            bottom = bar.region.y + bar.region.height
            assert title.region.y == 30 - bottom
            assert title.region.y >= 1
            await pilot.press("q")

    with tempfile.TemporaryDirectory() as raw:
        asyncio.run(scenario(Path(raw)))


def test_format_clock_and_eta_math():
    assert format_clock(0) == "0:00"
    assert format_clock(65) == "1:05"
    assert format_clock(3600) == "60:00"
    assert estimate_remaining(60, 0, 10) is None
    assert estimate_remaining(60, 10, 0) is None
    assert estimate_remaining(60, 5, 10) == 60
    assert estimate_remaining(30, 9, 10) == 30 / 9


def test_state_line_shows_elapsed_and_eta():
    from textual.widgets import Label

    async def scenario(tmp):
        log = tmp / "plan.log"
        log.write_text("TOTAL 4\n")
        app = ProgressScreen(str(log), "demo plan")
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.5)
            state = app.query_one("#progress-state", Label)
            assert "⏱" in str(state.content)
            with open(log, "a", encoding="utf-8") as handle:
                handle.write("OK Zm9v\n")
            await pilot.pause(0.5)
            assert "ETA ~" in str(app.query_one("#progress-state", Label).content)
            await pilot.press("q")

    with tempfile.TemporaryDirectory() as raw:
        asyncio.run(scenario(Path(raw)))

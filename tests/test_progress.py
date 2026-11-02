import asyncio
import base64
import tempfile
from pathlib import Path

from alfadoro.progress import EXIT_EARLY, EXIT_WATCHED, ProgressScreen, decode_label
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
    from textual.widgets import Log, ProgressBar

    async def scenario(tmp):
        log = tmp / "plan.log"
        log.write_text("TOTAL 2\nOK Zm9v\n")
        app = ProgressScreen(str(log), "demo plan")
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.5)
            log_widget = app.query_one("#progress-log", Log)
            bar = app.query_one("#progress-bar", ProgressBar)
            clock = app.query_one("#progress-percent", BigClock)
            assert (log_widget.region.x, log_widget.region.width) == (10, 80)
            assert log_widget.region.height == 15
            assert (bar.region.x, bar.region.width) == (10, 80)
            assert clock.region.x == (100 - clock.region.width) // 2
            await pilot.press("q")

    with tempfile.TemporaryDirectory() as raw:
        asyncio.run(scenario(Path(raw)))

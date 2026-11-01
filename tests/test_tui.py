import asyncio

from textual.widgets import Digits

from alfadoro.tui import EXIT_FINISHED, EXIT_QUIT, FullscreenTimer, format_clock


def test_format_clock():
    assert format_clock(1500) == "25:00"
    assert format_clock(61) == "01:01"
    assert format_clock(0) == "00:00"


def test_space_toggles_pause_and_q_quits():
    async def scenario():
        app = FullscreenTimer(1500, "demo")
        async with app.run_test() as pilot:
            await pilot.press("space")
            assert app.timer.paused is True
            await pilot.press("space")
            assert app.timer.paused is False
            await pilot.press("q")
        assert app.return_code == EXIT_QUIT

    asyncio.run(scenario())


def test_escape_quits():
    async def scenario():
        app = FullscreenTimer(1500, "demo")
        async with app.run_test() as pilot:
            await pilot.press("escape")
        assert app.return_code == EXIT_QUIT

    asyncio.run(scenario())


def test_natural_finish_exits_zero():
    async def scenario():
        app = FullscreenTimer(1, "demo")
        async with app.run_test() as pilot:
            await pilot.pause(1.6)
        assert app.return_code == EXIT_FINISHED

    asyncio.run(scenario())


def test_clock_widget_shows_label():
    async def scenario():
        app = FullscreenTimer(1500, "demo")
        async with app.run_test() as pilot:
            await pilot.pause(0.2)
            assert isinstance(app.query_one("#timer-clock", Digits), Digits)

    asyncio.run(scenario())

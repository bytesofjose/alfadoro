import asyncio
import re

from rich.text import Text

from alfadoro.tui import (
    BREAK_TONE,
    EXIT_FINISHED,
    EXIT_QUIT,
    EXIT_SKIPPED,
    FOCUS_TONE,
    BigClock,
    FullscreenTimer,
    format_clock,
    render_big,
)


def test_format_clock():
    assert format_clock(1500) == "25:00"
    assert format_clock(61) == "01:01"
    assert format_clock(0) == "00:00"


def test_render_big_geometry():
    first = render_big("25:00", True).split("\n")
    assert len(first) == 7
    assert all(len(line) == len(first[0]) for line in first)
    assert len(first[0]) > len("25:00")


def test_render_big_colon_blinks():
    assert render_big("00:01", True) != render_big("00:01", False)


def test_render_big_unknown_is_blank():
    assert render_big("ab", True) == render_big("  ", True)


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


def test_s_skips_phase_with_skip_code():
    async def scenario():
        app = FullscreenTimer(1500, "demo")
        async with app.run_test() as pilot:
            await pilot.press("s")
        assert app.return_code == EXIT_SKIPPED

    asyncio.run(scenario())


def test_keybinds_listed_once_in_help_only():
    from textual.widgets import Label

    async def scenario():
        app = FullscreenTimer(1500, "demo")
        async with app.run_test() as pilot:
            await pilot.pause(0.4)
            assert str(app.query_one("#timer-help", Label).content) == "q/Esc quit · s skip · space pause"
            assert str(app.query_one("#timer-state", Label).content) == ""
            await pilot.press("space")
            await pilot.pause(0.4)
            assert str(app.query_one("#timer-state", Label).content) == "paused"
            await pilot.press("q")

    asyncio.run(scenario())


def test_clock_tone_follows_phase_and_label_is_bold():
    from textual.widgets import Label

    async def scenario():
        app = FullscreenTimer(1500, "demo")
        async with app.run_test() as pilot:
            await pilot.pause(0.4)
            clock = app.query_one("#timer-clock", BigClock)
            assert clock.tone == FOCUS_TONE
            assert app.query_one("#timer-label", Label).styles.text_style.bold is True
            seen = {}
            orig = clock.update
            clock.update = lambda content: seen.setdefault("content", content) or orig(content)
            clock.show("12:34", True)
            assert isinstance(seen["content"], Text)
            assert seen["content"].style is not None
            await pilot.press("q")
        rest = FullscreenTimer(300, "rest", "break")
        async with rest.run_test() as pilot:
            await pilot.pause(0.4)
            assert rest.query_one("#timer-clock", BigClock).tone == BREAK_TONE
            await pilot.press("q")

    asyncio.run(scenario())


def test_clock_widget_shows_big_digits():
    async def scenario():
        app = FullscreenTimer(1500, "demo")
        async with app.run_test() as pilot:
            await pilot.pause(0.4)
            clock = app.query_one("#timer-clock", BigClock)
            assert re.match(r"^\d\d:\d\d$", clock.shown)
            assert "██" in render_big(clock.shown, True)
            assert "space" in str(app.query_one("#timer-help").content)

    asyncio.run(scenario())


def test_timer_screen_centers_clock_and_bar():
    from textual.widgets import ProgressBar

    async def scenario():
        app = FullscreenTimer(1500, "demo")
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.4)
            clock = app.query_one("#timer-clock", BigClock)
            bar = app.query_one("#timer-progress", ProgressBar)
            assert clock.region.x == (100 - clock.region.width) // 2
            assert (bar.region.x, bar.region.width) == (20, 60)
            inner_bar = app.query_one("Bar")
            assert inner_bar.region.x == bar.region.x
            assert inner_bar.region.width > bar.region.width * 0.8
            stack = app.query_one("#timer-stack")
            top = stack.region.y
            assert abs(top - (30 - (stack.region.y + stack.region.height))) <= 1
            assert top >= 1

    asyncio.run(scenario())

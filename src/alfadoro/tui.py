from textual.app import App, ComposeResult
from textual.containers import Center, Middle, Vertical
from textual.widgets import Label, ProgressBar, Static

from rich.text import Text

from .timer import Phase, PomodoroTimer, dump_state


TICK_SEC = 0.25
EXIT_FINISHED = 0
EXIT_QUIT = 1
EXIT_SKIPPED = 3
FOCUS_TONE = "#ffb3ba"
BREAK_TONE = "#baffc9"
SCALE = 2
GAP = "  "


GLYPHS = {
    "0": (
        "█████",
        "█   █",
        "█   █",
        "█   █",
        "█   █",
        "█   █",
        "█████",
    ),
    "1": (
        "    █",
        "    █",
        "    █",
        "    █",
        "    █",
        "    █",
        "    █",
    ),
    "2": (
        "█████",
        "    █",
        "    █",
        "█████",
        "█    ",
        "█    ",
        "█████",
    ),
    "3": (
        "█████",
        "    █",
        "    █",
        "█████",
        "    █",
        "    █",
        "█████",
    ),
    "4": (
        "█   █",
        "█   █",
        "█   █",
        "█████",
        "    █",
        "    █",
        "    █",
    ),
    "5": (
        "█████",
        "█    ",
        "█    ",
        "█████",
        "    █",
        "    █",
        "█████",
    ),
    "6": (
        "█████",
        "█    ",
        "█    ",
        "█████",
        "█   █",
        "█   █",
        "█████",
    ),
    "7": (
        "█████",
        "    █",
        "    █",
        "    █",
        "    █",
        "    █",
        "    █",
    ),
    "8": (
        "█████",
        "█   █",
        "█   █",
        "█████",
        "█   █",
        "█   █",
        "█████",
    ),
    "9": (
        "█████",
        "█   █",
        "█   █",
        "█████",
        "    █",
        "    █",
        "█████",
    ),
    ":": (
        "     ",
        "     ",
        "  █  ",
        "     ",
        "     ",
        "  █  ",
        "     ",
    ),
    "%": (
        "██   ",
        "██   ",
        "   █ ",
        "  █  ",
        " █   ",
        "   ██",
        "   ██",
    ),
    " ": (
        "     ",
        "     ",
        "     ",
        "     ",
        "     ",
        "     ",
        "     ",
    ),
}


def scale_row(row):
    return "".join(char * SCALE for char in row)


def render_big(text, colon_on=True):
    height = len(GLYPHS["0"])
    lines = ["" for _ in range(height)]
    for position, char in enumerate(text):
        if char == ":" and not colon_on:
            char = " "
        glyph = GLYPHS.get(char, GLYPHS[" "])
        for row in range(height):
            lines[row] += scale_row(glyph[row])
            if position < len(text) - 1:
                lines[row] += GAP
    return "\n".join(lines)


def format_clock(remaining_sec):
    total = max(0, int(remaining_sec))
    return "%02d:%02d" % (total // 60, total % 60)


class BigClock(Static):
    def __init__(self, clock_id="timer-clock", tone=None):
        super().__init__("", id=clock_id)
        self.shown = ""
        self.tone = tone

    def show(self, text, colon_on=True):
        if text == self.shown and colon_on == getattr(self, "shown_colon", None):
            return
        self.shown = text
        self.shown_colon = colon_on
        rendered = render_big(text, colon_on)
        if self.tone is None:
            self.update(rendered)
        else:
            self.update(Text(rendered, style=self.tone))


class FullscreenTimer(App):
    CSS = """
    Screen {
        background: #282a36;
    }
    #timer-stack {
        width: 1fr;
        height: auto;
        align: center middle;
    }
    #timer-label {
        width: 1fr;
        text-align: center;
        text-style: bold;
        margin-bottom: 1;
    }
    #timer-center-clock {
        width: 1fr;
        height: auto;
        margin-bottom: 1;
    }
    #timer-clock {
        width: auto;
        margin: 0;
    }
    #timer-state {
        width: 1fr;
        text-align: center;
        margin-bottom: 1;
    }
    #timer-help {
        width: 1fr;
        text-align: center;
        margin-bottom: 1;
    }
    #timer-center-bar {
        width: 1fr;
        height: auto;
    }
    #timer-barcol {
        width: 60%;
        height: auto;
    }
    #timer-progress {
        width: 1fr;
    }
    #timer-progress > Bar {
        width: 1fr;
    }
    """

    BINDINGS = [
        ("q", "quit_timer", "Quit"),
        ("escape", "quit_timer", "Quit"),
        ("s", "skip_phase", "Skip"),
        ("space", "toggle_pause", "Pause"),
    ]

    def __init__(self, total_sec, label="", phase="focus"):
        super().__init__()
        self.startup_sec = total_sec
        self.startup_label = label
        self.startup_phase = Phase.BREAK if phase == "break" else Phase.FOCUS
        self.timer = PomodoroTimer()

    def compose(self) -> ComposeResult:
        yield Middle(
            Vertical(
                Label("", id="timer-label"),
                Center(BigClock(), id="timer-center-clock"),
                Label("", id="timer-state"),
                Label("q/Esc quit · s skip · space pause", id="timer-help"),
                Center(
                    Vertical(
                        ProgressBar(total=100, show_eta=False, id="timer-progress"),
                        id="timer-barcol",
                    ),
                    id="timer-center-bar",
                ),
                id="timer-stack",
            )
        )

    def on_mount(self):
        self.timer.start(self.startup_sec, self.startup_phase, self.startup_label)
        self.query_one("#timer-label", Label).update(self.timer.label)
        self.query_one("#timer-clock", BigClock).tone = (
            BREAK_TONE if self.startup_phase == Phase.BREAK else FOCUS_TONE
        )
        self.set_interval(TICK_SEC, self.on_tick)
        self.on_tick()

    def on_tick(self):
        snapshot = self.timer.advance(TICK_SEC)
        whole = max(0, int(self.timer.remaining_sec))
        colon_on = whole % 2 == 0
        self.query_one("#timer-clock", BigClock).show(format_clock(whole), colon_on)
        bar = self.query_one("#timer-progress", ProgressBar)
        bar.update(total=self.timer.total_sec or 1, progress=self.timer.elapsed_sec())
        state = self.query_one("#timer-state", Label)
        if snapshot["paused"]:
            state.update("paused")
        else:
            state.update("")
        if snapshot["phase"] == Phase.DONE.value:
            dump_state(
                self.timer.label,
                Phase.DONE,
                0.0,
                self.timer.total_sec,
                "finished",
            )
            self.exit(return_code=EXIT_FINISHED)

    def action_toggle_pause(self):
        if self.timer.paused:
            self.timer.resume()
        else:
            self.timer.pause()
        self.on_tick()

    def action_skip_phase(self):
        dump_state(
            self.timer.label,
            self.timer.phase,
            self.timer.remaining_sec,
            self.timer.total_sec,
            "skipped",
        )
        self.timer.quit()
        self.exit(return_code=EXIT_SKIPPED)

    def action_quit_timer(self):
        dump_state(
            self.timer.label,
            self.timer.phase,
            self.timer.remaining_sec,
            self.timer.total_sec,
            "quit",
        )
        self.timer.quit()
        self.exit(return_code=EXIT_QUIT)

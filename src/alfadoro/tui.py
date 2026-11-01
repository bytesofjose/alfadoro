from textual.app import App, ComposeResult
from textual.containers import Center, Middle
from textual.widgets import Digits, Footer, Label, ProgressBar

from .timer import Phase, PomodoroTimer


TICK_SEC = 0.25
EXIT_FINISHED = 0
EXIT_QUIT = 1


def format_clock(remaining_sec):
    total = max(0, int(remaining_sec))
    return "%02d:%02d" % (total // 60, total % 60)


class FullscreenTimer(App):
    BINDINGS = [
        ("q", "quit_timer", "Quit"),
        ("escape", "quit_timer", "Quit"),
        ("space", "toggle_pause", "Pause"),
    ]

    def __init__(self, total_sec, label="", phase="focus"):
        super().__init__()
        self.startup_sec = total_sec
        self.startup_label = label
        self.startup_phase = Phase.BREAK if phase == "break" else Phase.FOCUS
        self.timer = PomodoroTimer()
        self.shown_second = -1

    def compose(self) -> ComposeResult:
        yield Middle(
            Center(Label("", id="timer-label")),
            Center(Digits("00:00", id="timer-clock")),
            Center(ProgressBar(total=100, show_eta=False, id="timer-progress")),
            Center(Label("", id="timer-state")),
        )
        yield Footer()

    def on_mount(self):
        self.timer.start(self.startup_sec, self.startup_phase, self.startup_label)
        self.query_one("#timer-label", Label).update(self.timer.label)
        self.set_interval(TICK_SEC, self.on_tick)
        self.on_tick()

    def on_tick(self):
        snapshot = self.timer.advance(TICK_SEC)
        whole = max(0, int(self.timer.remaining_sec))
        if whole != self.shown_second:
            self.shown_second = whole
            self.query_one("#timer-clock", Digits).update(format_clock(whole))
        bar = self.query_one("#timer-progress", ProgressBar)
        bar.update(total=self.timer.total_sec or 1, progress=self.timer.elapsed_sec())
        state = self.query_one("#timer-state", Label)
        if snapshot["paused"]:
            state.update("paused — space resumes · q quits")
        else:
            state.update("space pauses · q quits")
        if snapshot["phase"] == Phase.DONE.value:
            self.exit(return_code=EXIT_FINISHED)

    def action_toggle_pause(self):
        if self.timer.paused:
            self.timer.resume()
        else:
            self.timer.pause()
        self.on_tick()

    def action_quit_timer(self):
        self.timer.quit()
        self.exit(return_code=EXIT_QUIT)

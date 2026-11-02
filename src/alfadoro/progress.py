import base64
import os
import time

from textual.app import App, ComposeResult
from textual.containers import Center, Middle, Vertical
from textual.widgets import Label, Log, ProgressBar

from .tui import BigClock


LOG_HEIGHT_FRACTION = 0.5
MIN_LOG_ROWS = 5
CHROME_ROWS = 16


POLL_SEC = 0.25
EXIT_WATCHED = 0
EXIT_EARLY = 1


def format_clock(total_seconds):
    total_seconds = max(0, int(total_seconds))
    return "%d:%02d" % (total_seconds // 60, total_seconds % 60)


def estimate_remaining(elapsed_sec, done, total):
    if done <= 0 or total <= 0:
        return None
    return max(0.0, elapsed_sec / done * (total - done))
def decode_label(part):
    try:
        return base64.b64decode(part).decode("utf-8", "replace")
    except Exception:
        return part


class ProgressScreen(App):
    CSS = """
    #progress-stack {
        width: 1fr;
        height: auto;
        align: center middle;
    }
    #progress-title {
        width: 1fr;
        text-align: center;
        margin-bottom: 1;
    }
    #progress-center-clock {
        width: 1fr;
        height: auto;
        margin-bottom: 1;
    }
    #progress-percent {
        width: auto;
        margin: 0;
    }
    #progress-state {
        width: 1fr;
        text-align: center;
        margin-bottom: 1;
    }
    #progress-center-col {
        width: 1fr;
        height: auto;
    }
    #progress-log {
        width: 1fr;
        margin-bottom: 1;
    }
    #progress-col {
        width: 80%;
        height: auto;
    }
    #progress-bar {
        width: 1fr;
    }
    #progress-bar > Bar {
        width: 1fr;
    }
    """

    BINDINGS = [
        ("q", "quit_screen", "Close"),
        ("escape", "quit_screen", "Close"),
    ]

    def __init__(self, log_path, title=""):
        super().__init__()
        self.log_path = log_path
        self.screen_title = title
        self.offset = 0
        self.total = 0
        self.done = 0
        self.failed = 0
        self.current = ""
        self.finished = False
        self.summary = ""
        self.started = time.monotonic()

    def compose(self) -> ComposeResult:
        yield Middle(
            Vertical(
                Label("", id="progress-title"),
                Center(BigClock("progress-percent"), id="progress-center-clock"),
                Label("", id="progress-state"),
                Center(
                    Vertical(
                        Log(id="progress-log", max_lines=200),
                        ProgressBar(total=100, show_eta=False, id="progress-bar"),
                        id="progress-col",
                    ),
                    id="progress-center-col",
                ),
                id="progress-stack",
            )
        )

    def on_mount(self):
        self.query_one("#progress-title", Label).update(self.screen_title)
        self.fit_log()
        self.set_interval(POLL_SEC, self.poll_log)
        self.poll_log()

    def on_resize(self, event):
        self.fit_log()

    def fit_log(self):
        height = self.screen.size.height
        budgeted = max(MIN_LOG_ROWS, min(int(height * LOG_HEIGHT_FRACTION), height - CHROME_ROWS))
        self.query_one("#progress-log", Log).styles.height = budgeted

    def poll_log(self):
        try:
            size = os.path.getsize(self.log_path)
        except OSError:
            return
        if size < self.offset:
            self.offset = 0
        if size == self.offset:
            return
        with open(self.log_path, "r", encoding="utf-8", errors="replace") as handle:
            handle.seek(self.offset)
            chunk = handle.read()
            self.offset = handle.tell()
        for line in chunk.splitlines():
            self.apply_line(line.strip())

    def apply_line(self, line):
        if not line:
            return
        event, _, rest = line.partition(" ")
        if event == "TOTAL":
            try:
                self.total = max(0, int(rest.strip()))
            except ValueError:
                self.total = 0
        elif event == "OK":
            self.done += 1
            self.current = decode_label(rest.strip())
            self.write_result(True, self.current)
        elif event == "FAIL":
            self.done += 1
            self.failed += 1
            self.current = decode_label(rest.strip())
            self.write_result(False, self.current)
        elif event == "END":
            self.finished = True
            try:
                parts = rest.split()
                failed, added, removed = int(parts[1]), int(parts[2]), int(parts[3])
            except (IndexError, ValueError):
                failed, added, removed = 1, 1, 1
            if failed == 0 and added == 0 and removed == 0:
                self.exit(return_code=EXIT_WATCHED)
                return
        elif event == "NOTE":
            self.write_note(decode_label(rest.strip()))
        self.refresh_screen()

    def write_result(self, ok, label):
        mark = "✓" if ok else "✗"
        self.query_one("#progress-log", Log).write_line(f"{mark} {label}")

    def write_note(self, label):
        self.query_one("#progress-log", Log).write_line(label[:300])

    def percent(self):
        if self.total <= 0:
            return 0
        return min(100, self.done * 100 // self.total)

    def refresh_screen(self):
        shown = self.query_one(BigClock)
        shown.show(f"{self.percent()}%", False)
        state = self.query_one("#progress-state", Label)
        bar = self.query_one("#progress-bar", ProgressBar)
        bar.update(total=max(1, self.total), progress=self.done)
        elapsed = format_clock(time.monotonic() - self.started)
        if self.finished:
            state.update(f"done {self.done}/{self.total}, {self.failed} failed · ⏱ {elapsed} — q to close")
        elif self.total <= 0:
            state.update(f"waiting for worker… · ⏱ {elapsed}")
        else:
            eta = estimate_remaining(time.monotonic() - self.started, self.done, self.total)
            eta_text = f"ETA ~{format_clock(eta)}" if eta is not None else "ETA …"
            state.update(f"{self.done}/{self.total} · writing: {self.current} · ⏱ {elapsed} · {eta_text}")

    def action_quit_screen(self):
        self.exit(return_code=EXIT_WATCHED if self.finished else EXIT_EARLY)

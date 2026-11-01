from dataclasses import dataclass
from enum import Enum


class Phase(str, Enum):
    IDLE = "idle"
    FOCUS = "focus"
    BREAK = "break"
    DONE = "done"
    QUIT = "quit"


RUNNING_PHASES = (Phase.FOCUS, Phase.BREAK)


@dataclass
class PomodoroTimer:
    phase: Phase = Phase.IDLE
    total_sec: float = 0.0
    remaining_sec: float = 0.0
    paused: bool = False
    label: str = ""

    def start(self, total_sec, phase, label=""):
        self.total_sec = max(0.0, float(total_sec))
        self.remaining_sec = self.total_sec
        self.phase = phase
        self.paused = False
        self.label = label
        return self.snapshot()

    def pause(self):
        if self.phase in RUNNING_PHASES:
            self.paused = True
        return self.snapshot()

    def resume(self):
        if self.phase in RUNNING_PHASES:
            self.paused = False
        return self.snapshot()

    def advance(self, seconds):
        if self.paused or self.phase not in RUNNING_PHASES:
            return self.snapshot()
        self.remaining_sec = max(0.0, self.remaining_sec - float(seconds))
        if self.remaining_sec <= 0.0:
            self.phase = Phase.DONE
            self.paused = False
        return self.snapshot()

    def quit(self):
        if self.phase in RUNNING_PHASES:
            self.phase = Phase.QUIT
        return self.snapshot()

    def elapsed_sec(self):
        return max(0.0, self.total_sec - self.remaining_sec)

    def snapshot(self):
        return {
            "phase": self.phase.value,
            "total_sec": self.total_sec,
            "remaining_sec": self.remaining_sec,
            "paused": self.paused,
            "label": self.label,
        }

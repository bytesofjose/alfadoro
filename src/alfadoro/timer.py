from dataclasses import dataclass
from enum import Enum
import json
import os
import time


def state_path():
    base = os.environ.get("XDG_CACHE_HOME", os.path.join(os.path.expanduser("~"), ".cache"))
    return os.path.join(base, "alfadoro", "state.json")


def dump_state(label, phase, remaining_sec, total_sec, ended):
    try:
        path = state_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        payload = {
            "label": label,
            "phase": phase.value if isinstance(phase, Phase) else str(phase),
            "remaining_sec": int(max(0.0, float(remaining_sec))),
            "total_sec": float(total_sec),
            "ended": ended,
            "ts": int(time.time()),
        }
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(payload, handle)
    except OSError:
        pass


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

from fastapi import FastAPI, Response
from pydantic import BaseModel, Field

from .timer import Phase, PomodoroTimer


class SessionRequest(BaseModel):
    key: str = Field(min_length=1)
    minutes: int = Field(default=25, ge=1, le=180)
    label: str = ""
    phase: str = "focus"


class SessionView(BaseModel):
    key: str
    phase: str
    total_sec: float
    remaining_sec: float
    paused: bool
    label: str
    created: bool = False


app = FastAPI(
    title="alfadoro",
    version="0.1.0",
    description="Standalone pomodoro timer with an idempotent local API for workflow integration",
)

sessions: dict = {}


def build_view(key, created):
    entry = sessions[key]
    snapshot = entry["timer"].snapshot()
    return SessionView(
        key=key,
        phase=snapshot["phase"],
        total_sec=snapshot["total_sec"],
        remaining_sec=snapshot["remaining_sec"],
        paused=snapshot["paused"],
        label=snapshot["label"],
        created=created,
    )


def lookup_timer(key):
    entry = sessions.get(key)
    if entry is None:
        return None
    return entry["timer"]


@app.get("/health", description="Liveness probe for installers and supervisors")
def health():
    return {"ok": True}


@app.put("/v1/session", description="Create a session or replay the one already stored under this key")
def put_session(request: SessionRequest, response: Response):
    if request.key in sessions:
        response.status_code = 200
        return build_view(request.key, False)
    timer = PomodoroTimer()
    phase = Phase.BREAK if request.phase == "break" else Phase.FOCUS
    timer.start(request.minutes * 60, phase, request.label)
    sessions[request.key] = {"timer": timer}
    response.status_code = 200
    return build_view(request.key, True)


@app.get("/v1/session", description="Read one session by key")
def get_session(key: str):
    timer = lookup_timer(key)
    if timer is None:
        return Response(status_code=404)
    return build_view(key, False)


@app.post("/v1/session/pause", description="Pause a session; pausing a paused session is a no-op success")
def pause_session(key: str):
    timer = lookup_timer(key)
    if timer is None:
        return Response(status_code=404)
    timer.pause()
    return build_view(key, False)


@app.post("/v1/session/resume", description="Resume a session; resuming a running session is a no-op success")
def resume_session(key: str):
    timer = lookup_timer(key)
    if timer is None:
        return Response(status_code=404)
    timer.resume()
    return build_view(key, False)


@app.post("/v1/session/quit", description="Quit a session; quitting a finished session keeps its state")
def quit_session(key: str):
    timer = lookup_timer(key)
    if timer is None:
        return Response(status_code=404)
    timer.quit()
    return build_view(key, False)


@app.delete("/v1/session", description="Close a session; closing an unknown key reports not found")
def delete_session(key: str):
    if key not in sessions:
        return Response(status_code=404)
    del sessions[key]
    return {"key": key, "closed": True}

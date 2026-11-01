from fastapi.testclient import TestClient

from alfadoro import api
from alfadoro.api import app


def fresh_client():
    api.sessions.clear()
    return TestClient(app)


def test_health():
    assert fresh_client().get("/health").json() == {"ok": True}


def test_put_creates_then_replays_same_key():
    client = fresh_client()
    first = client.put("/v1/session", json={"key": "tb-1", "minutes": 25, "label": "demo"}).json()
    second = client.put("/v1/session", json={"key": "tb-1", "minutes": 99, "label": "other"}).json()
    assert first["created"] is True
    assert second["created"] is False
    assert second["total_sec"] == first["total_sec"] == 1500
    assert second["label"] == "demo"


def test_pause_resume_are_idempotent():
    client = fresh_client()
    client.put("/v1/session", json={"key": "tb-2", "minutes": 25})
    assert client.post("/v1/session/pause", params={"key": "tb-2"}).json()["paused"] is True
    assert client.post("/v1/session/pause", params={"key": "tb-2"}).json()["paused"] is True
    assert client.post("/v1/session/resume", params={"key": "tb-2"}).json()["paused"] is False
    assert client.post("/v1/session/resume", params={"key": "tb-2"}).json()["paused"] is False


def test_unknown_key_is_404():
    client = fresh_client()
    assert client.get("/v1/session", params={"key": "missing"}).status_code == 404
    assert client.post("/v1/session/pause", params={"key": "missing"}).status_code == 404
    assert client.post("/v1/session/resume", params={"key": "missing"}).status_code == 404
    assert client.post("/v1/session/quit", params={"key": "missing"}).status_code == 404
    assert client.delete("/v1/session", params={"key": "missing"}).status_code == 404


def test_quit_and_delete_lifecycle():
    client = fresh_client()
    client.put("/v1/session", json={"key": "tb-3", "minutes": 25})
    assert client.post("/v1/session/quit", params={"key": "tb-3"}).json()["phase"] == "quit"
    assert client.delete("/v1/session", params={"key": "tb-3"}).json() == {"key": "tb-3", "closed": True}
    assert client.get("/v1/session", params={"key": "tb-3"}).status_code == 404


def test_openapi_schema_lists_sessions():
    schema = fresh_client().get("/openapi.json").json()
    assert "/v1/session" in schema["paths"]
    assert schema["info"]["title"] == "alfadoro"

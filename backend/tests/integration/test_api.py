from fastapi.testclient import TestClient
import pytest
from app.main import app


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", ":memory:")
    monkeypatch.setenv("CTM_ADMIN_TOKEN", "test")
    with TestClient(app) as c:
        yield c


def test_roles_and_restore(client):
    assert client.get("/api/admin").status_code == 403
    assert client.post("/api/admin", json={"action": "start", "revision": 1}).status_code == 403
    client.headers["authorization"] = "Bearer test"
    def send(action, revision, **kw):
        return client.post("/api/admin", json=dict(action=action, revision=revision, **kw))
    scene = send("snapshot", 1).json()["scene"]
    assert send("step", 1).status_code == 409
    scene["objects"]["scout_blue"]["kind"] = "new"
    assert send("edit", 2, scene=scene).status_code == 422
    scene["packs"]["modern"]["types"]["new"] = {"name":"Test","symbol":"tank","hp":105}
    assert send("edit", 2, scene=scene).status_code == 200
    assert send("step", 3).json()["tick"] == 1
    restored = send("restore", 4, snapshot=2).json()
    assert restored["tick"] == 0
    assert "new" not in restored["scene"]["packs"]["modern"]["types"]


def test_background(client):
    client.headers["authorization"] = "Bearer test"
    client.post("/api/admin", json={"action":"start","revision":1})
    import time
    time.sleep(.35)
    with client.websocket_connect("/api/live") as ws:
        state = ws.receive_json()
        assert state["tick"] >= 2 and "initial" not in state

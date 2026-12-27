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


def test_postgres(tmp_path):
    import os
    from app.store import Store
    url = os.getenv("CTM_TEST_EMPTY_POSTGRES")
    if not url:
        pytest.skip("Requires an empty temporary PostgreSQL database")
    db = Store(url)
    assert db.query("SELECT COUNT(*) FROM journal").fetchone()[0] == 0
    with pytest.raises(RuntimeError, match="bereits aktiv"):
        Store(url)
    world = db.load()
    world.rule_version = db.draft("PG", world.scene.rules, "editor")
    assert db.rules(world.rule_version) == world.scene.rules
    world.advance(300)
    db.save(world, "snapshot")
    world.advance(70)
    db.save(world, "clock")
    db.db.close()
    again = Store(url)
    assert again.load() == world
    assert again.load(2).tick == 300
    again.db.close()


def test_access_and_versions(client, monkeypatch):
    monkeypatch.setenv("CTM_READER_TOKEN", "read")
    monkeypatch.setenv("CTM_EDITOR_TOKEN", "edit")
    draft = {"name": "Testrunde", "rules": {"patrol_step": 18, "patrol_interval": 2}}

    def send(action, revision, **kw):
        return client.post("/api/admin", json=dict(action=action, revision=revision, **kw))

    client.headers["authorization"] = "Bearer read"
    assert client.get("/api/admin").json()["role"] == "reader"
    assert client.post("/api/admin/rules", json=draft).status_code == 403
    assert send("snapshot", 1).status_code == 403
    client.headers["authorization"] = "Bearer edit"
    assert send("activate", 1, version=0).status_code == 403
    assert send("start", 1).status_code == 403
    invalid = {"name": "Falsch", "rules": {"patrol_step": -1}}
    assert client.post("/api/admin/rules", json=invalid).status_code == 422
    assert client.post("/api/admin/rules", json=draft).json()["id"] == 1
    assert len(client.get("/api/admin").json()["versions"]) == 1

    client.headers["authorization"] = "Bearer test"
    snap = send("snapshot", 1).json()
    snap["scene"]["rules"] = draft["rules"]
    assert send("edit", 2, scene=snap["scene"]).status_code == 409
    assert send("activate", 2, version=999).status_code == 422
    state = send("activate", 2, version=1).json()
    assert state["rule_version"] == 1
    assert state["scene"]["rules"] == draft["rules"]
    assert send("step", 3).json()["tick"] == 1
    rolled = send("activate", 4, version=0).json()
    assert rolled["tick"] == 1 and rolled["scene"]["rules"]["patrol_step"] == 6
    assert send("start", 5).status_code == 200
    assert send("activate", 6, version=1).status_code == 409
    restored = send("restore", 6, snapshot=2).json()
    assert restored["rule_version"] is None and restored["tick"] == 0
    monkeypatch.setenv("CTM_EDITOR_TOKEN", "test")
    assert client.get("/api/admin").status_code == 403


def test_version_recovery(tmp_path):
    from app.store import Store
    from engine.world import Rules
    path = str(tmp_path / "versions.sqlite")
    db = Store(path)
    state = db.load()
    state.rule_version = db.draft("Neu", Rules(patrol_step=8), "editor")
    state.scene.rules = db.rules(state.rule_version)
    db.save(state, "activate #1", "developer")
    state.advance(20)
    db.save(state, "clock")
    db.db.close()
    recovered = Store(path)
    assert recovered.load() == state
    assert recovered.versions()[0]["rules"] == state.scene.rules
    recovered.db.close()


def test_deploy(client,monkeypatch):
    monkeypatch.setenv("CTM_BLUE_TOKEN","blue-only")
    client.headers["authorization"] = "Bearer test"
    def control(action,rev):
        return client.post("/api/admin",json={"action":action,"revision":rev})
    assert control("training",1).status_code == 200
    cmd = dict(side="blue",kind="armor",count=2,mission="attack",revision=2)
    assert client.post("/api/orders",json=cmd).status_code == 409
    assert control("start",2).status_code == 200
    cmd["revision"] = 3
    client.headers["authorization"] = "Bearer blue-only"
    assert control("pause",3).status_code == 403
    assert client.post("/api/orders",json={**cmd,"side":"red"}).status_code == 403
    assert client.post("/api/orders",json=cmd).status_code == 200
    assert client.post("/api/orders",json=cmd).status_code == 409


def test_global_commands(client,monkeypatch):
    monkeypatch.setenv("CTM_BLUE_TOKEN","blue-only")
    client.headers["authorization"]="Bearer test"
    for rev,action in enumerate(("training","start"),1):
        assert client.post("/api/admin",json={"action":action,"revision":rev}).is_success
    client.headers["authorization"]="Bearer blue-only"
    def control(action,rev,side="blue"):
        return client.post("/api/global",json=dict(command=action,side=side,revision=rev))
    def package(rev):
        return client.post("/api/orders",json=dict(side="blue",revision=rev,
            package={"rifle":1,"armor":1},profile="mission",mission="attack",points=[[300,500]]))
    assert control("stop",3,"red").status_code==403
    assert control("stop",3).is_success
    assert package(4).status_code==422
    assert control("resume",4).is_success
    assert package(5).is_success
    for rev,action in enumerate(("rally","retreat","defend","resume"),6):
        assert control(action,rev).is_success
    assert app.state.world.battle.overrides=={}
    assert app.state.world.battle.orders["1"].mission=="attack"


def test_weapon_configuration(client,monkeypatch):
    from copy import deepcopy
    client.headers["authorization"] = "Bearer test"
    def command(action, rev, **kw):
        return client.post("/api/admin", json=dict(action=action, revision=rev, **kw))
    initial = command("training",1).json()["battle"]["weapons"]
    weapons = deepcopy(initial)
    weapons["rifle"]["damage"]["armor"] = 42
    weapons["gun"]["spread"] = 17
    monkeypatch.setenv("CTM_EDITOR_TOKEN","edit")
    client.headers["authorization"] = "Bearer edit"
    assert command("weapons",2,weapons=weapons).status_code==403
    client.headers["authorization"] = "Bearer test"
    for patch in ({"minimum":999},{"spread":101},{"cooldown":0},{"speed":-1},{"damage":{"base":1}}):
        broken = deepcopy(weapons)
        broken["rifle"].update(patch)
        assert command("weapons",2,weapons=broken).status_code==422
    assert app.state.world.battle.weapons["gun"].spread==0
    assert command("weapons",2,weapons=weapons).json()["battle"]["weapons"]==weapons
    assert command("weapons",2,weapons=initial).status_code==409
    assert command("snapshot",3).is_success
    assert command("start",4).is_success
    assert command("weapons",5,weapons=initial).status_code==409
    assert command("reset",5).json()["battle"]["weapons"]==initial
    assert command("restore",6,snapshot=4).json()["battle"]["weapons"]==weapons


def test_route_preview_does_not_change_live_state(client):
    assert client.get("/api/admin/routes").status_code == 403
    client.headers["authorization"] = "Bearer test"
    def control(action, revision, **options):
        return client.post("/api/admin", json=dict(action=action, revision=revision, **options))
    assert control("training", 1, river=True).is_success
    assert control("start", 2).is_success
    assert client.post("/api/orders", json=dict(side="blue", kind="rifle", count=1,
                       mission="attack", revision=3)).is_success
    assert control("pause", 4).is_success
    before = app.state.world.digest()
    preview = client.get("/api/admin/routes").json()
    assert preview["units"]["blue_1"]["goal"] == [300, 95]
    assert preview["units"]["blue_1"]["next"] is not None
    assert app.state.world.digest() == before


def test_economy_commands(client, monkeypatch):
    monkeypatch.setenv("CTM_BLUE_TOKEN", "blue-only")
    client.headers["authorization"] = "Bearer test"
    assert client.post("/api/admin", json={"action": "training", "revision": 1,
                                          "economy": True}).is_success
    assert client.post("/api/admin", json={"action": "start", "revision": 2}).is_success
    client.headers["authorization"] = "Bearer blue-only"
    production = {"side": "blue", "revision": 3, "kind": "rifle", "count": 1}
    assert client.post("/api/production", json={**production, "side": "red"}).status_code == 403
    assert client.post("/api/production", json=production).is_success
    assert client.post("/api/orders", json={"side": "blue", "revision": 4,
        "package": {"collector": 1}, "mission": "collect", "resource": 6}).is_success
    assert app.state.world.battle.economy.stock["blue"] == 0
    assert app.state.world.battle.orders["1"].resource == 6


def test_admin_can_switch_skin_while_running(client):
    client.headers["authorization"] = "Bearer test"
    def control(action, revision, **options):
        return client.post("/api/admin", json=dict(action=action, revision=revision, **options))
    assert control("start", 1).is_success
    assert control("skin", 2, skin="unknown").status_code == 422
    changed = control("skin", 2, skin="contrast").json()
    assert changed["status"] == "running" and changed["skin"] == "contrast"
    with client.websocket_connect("/api/live") as ws:
        assert ws.receive_json()["skin"] == "contrast"
    assert app.state.store.load().skin == "contrast"


def test_skin_selection_survives_training_and_reset(client):
    client.headers["authorization"] = "Bearer test"
    for revision, action, options in [
        (1, "skin", {"skin": "modern-military-3d"}),
        (2, "training", {}),
        (3, "reset", {}),
        (4, "new", {}),
    ]:
        result = client.post("/api/admin", json=dict(action=action, revision=revision, **options))
        assert result.is_success
        assert result.json()["skin"] == "modern-military-3d"


def test_two_players_can_join_and_issue_orders(client, monkeypatch):
    monkeypatch.setenv("CTM_BLUE_TOKEN", "blue-test")
    monkeypatch.setenv("CTM_RED_TOKEN", "red-test")
    admin = {"Authorization": "Bearer test"}
    blue = {"Authorization": "Bearer blue-test"}
    red = {"Authorization": "Bearer red-test"}
    assert client.get("/api/party", headers=blue).json() == {"side": "blue"}
    assert client.get("/api/party", headers=red).json() == {"side": "red"}
    assert client.get("/api/party", headers=admin).status_code == 403
    assert client.post("/api/admin", headers=admin,
                       json={"action": "training", "revision": 1}).is_success
    assert client.post("/api/admin", headers=admin,
                       json={"action": "start", "revision": 2}).is_success
    command = {"mission": "hill", "package": {"rifle": 1}, "revision": 3, "generation": 2}
    assert client.post("/api/orders", headers=blue, json={**command, "side": "red"}).status_code == 403
    first = client.post("/api/orders", headers=blue, json={**command, "side": "blue"})
    assert first.json() == {"revision": 4}
    conflict = client.post("/api/orders", headers=red, json={**command, "side": "red"})
    assert conflict.status_code == 409
    assert conflict.json()["detail"] == {"revision": 4, "generation": 2}
    replied = client.post("/api/orders", headers=red,
                          json={**command, "side": "red", "revision": 4})
    assert replied.json() == {"revision": 5}
    assert client.post("/api/orders", headers=blue,
                       json={**command, "side": "blue", "revision": 5, "generation": 0}).status_code == 409
    with client.websocket_connect("/api/live") as ws:
        state = ws.receive_json()
        assert {o["side"] for o in state["battle"]["orders"].values()} == {"blue", "red"}


def test_lobby_lists_places_and_issues_tokens(client):
    assert client.get("/api/lobby").json() == {"game": None, "game_id": None, "seats": {}}
    blue = client.post("/api/lobby/join", json={"name":"Ada","side":"blue","start":True})
    assert blue.status_code == 201
    assert client.get("/api/lobby").json() == {"game":"running","game_id":2,"seats":{"blue":"Ada"}}
    assert client.post("/api/lobby/join", json={"name":"Other","side":"blue"}).status_code == 409
    red = client.post("/api/lobby/join", json={"name":"Ben","side":"red"})
    assert red.status_code == 201
    assert "token" not in client.get("/api/lobby").text
    token = {"Authorization":"Bearer "+red.json()["token"]}
    assert client.get("/api/party", headers=token).json() == {"side":"red","name":"Ben"}
    assert client.post("/api/orders", headers=token, json={
        "side":"red","revision":2,"generation":2,"mission":"hill","package":{"rifle":1}
    }).is_success
    assert client.post("/api/lobby/leave", headers=token).is_success
    assert client.get("/api/party", headers=token).status_code == 403
    assert client.get("/api/lobby").json()["seats"] == {"blue":"Ada"}


def test_clock_retries_rejected_tick(client, monkeypatch):
    import sqlite3
    from time import monotonic, sleep

    store = app.state.store
    save = store.save
    attempted = []

    def interrupted_save(state, action, actor="system"):
        if action == "clock":
            attempted.append(state.tick)
            if len(attempted) == 1:
                error = sqlite3.OperationalError("database is locked")
                error.sqlite_errorcode = sqlite3.SQLITE_BUSY
                raise error
        return save(state, action, actor)

    monkeypatch.setattr(store, "save", interrupted_save)
    client.headers["authorization"] = "Bearer test"
    assert client.post("/api/admin", json={"action": "start", "revision": 1}).is_success
    deadline = monotonic() + 3
    while app.state.world.tick < 2 and monotonic() < deadline:
        sleep(.025)
    assert app.state.world.tick >= 2
    assert attempted[:3] == [1, 1, 2]
    saved = store.query("SELECT tick FROM journal WHERE action='clock' ORDER BY id LIMIT 2").fetchall()
    assert saved == [(1,), (2,)]
    assert client.get("/health").is_success


def test_clock_pauses_after_unrecoverable_write(client, monkeypatch):
    import sqlite3
    from time import monotonic, sleep

    store = app.state.store
    save = store.save

    def broken_save(state, action, actor="system"):
        if action == "clock":
            raise sqlite3.OperationalError("disk is full")
        return save(state, action, actor)

    monkeypatch.setattr(store, "save", broken_save)
    client.headers["authorization"] = "Bearer test"
    assert client.post("/api/admin", json={"action": "start", "revision": 1}).is_success
    deadline = monotonic() + 3
    while app.state.world.status != "paused" and monotonic() < deadline:
        sleep(.025)
    assert app.state.world.status == "paused"
    assert app.state.world.tick == 0
    monkeypatch.setattr(store, "save", save)
    assert client.post("/api/admin", json={"action": "start", "revision": 2}).is_success
    deadline = monotonic() + 3
    while app.state.world.tick == 0 and monotonic() < deadline:
        sleep(.025)
    assert app.state.world.tick > 0

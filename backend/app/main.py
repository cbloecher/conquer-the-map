import asyncio
from contextlib import asynccontextmanager, suppress
import os
import secrets
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException, WebSocket, WebSocketDisconnect

from app.store import Store, scenario
from engine.world import Model, Scenario, State


async def clock(app):
    loop = asyncio.get_running_loop()
    previous = loop.time()
    remainder = 0.0
    while True:
        await asyncio.sleep(.025)
        now = loop.time()
        state = app.state.world
        if state.status == "running":
            remainder += (now - previous) * state.speed
            for _ in range(min(10, int(remainder * 10))):
                candidate = state.model_copy(deep=True)
                candidate.advance(1)
                app.state.store.save(candidate, "clock")
                app.state.world = state = candidate
                remainder -= .1
        else:
            remainder = 0
        previous = now


@asynccontextmanager
async def lifespan(app):
    app.state.store = Store()
    app.state.world = app.state.store.load()
    app.state.task = asyncio.create_task(clock(app))
    try:
        yield
    finally:
        app.state.task.cancel()
        with suppress(asyncio.CancelledError):
            await app.state.task
        app.state.store.db.close()


app = FastAPI(lifespan=lifespan)


def admin(authorization: str = Header("")):
    token = os.environ.get("CTM_ADMIN_TOKEN")
    if not token or not secrets.compare_digest(authorization.encode(), f"Bearer {token}".encode()):
        raise HTTPException(403, "Adminzugang erforderlich")


@app.get("/health")
async def health():
    if app.state.task.done():
        raise HTTPException(503)
    return {"ok": True}


@app.websocket("/api/live")
async def live(ws: WebSocket):
    await ws.accept()
    previous = None
    try:
        while True:
            state = app.state.world
            if previous is not state:
                await ws.send_json(state.model_dump(exclude={"initial", "rng"}))
                previous = state
            try:
                await asyncio.wait_for(ws.receive_text(), .1)
            except TimeoutError:
                pass
    except WebSocketDisconnect:
        pass


class Command(Model):
    action: Literal["start", "pause", "step", "end", "reset", "speed", "snapshot", "restore", "edit", "new"]
    revision: int
    speed: Literal[1, 2, 4] = 1
    seed: int = 42
    snapshot: int = 0
    scene: Scenario | None = None


@app.get("/api/admin", dependencies=[Depends(admin)])
async def history():
    store = app.state.store
    return {"snapshots": store.query("SELECT id,tick FROM journal WHERE action='snapshot' ORDER BY id DESC").fetchall(),
            "events": store.query("SELECT action,tick FROM journal WHERE actor='admin' ORDER BY id DESC LIMIT 10").fetchall()}


@app.post("/api/admin", dependencies=[Depends(admin)])
async def command(cmd: Command):
    store = app.state.store
    state = app.state.world.model_copy(deep=True)
    if cmd.revision != state.revision:
        raise HTTPException(409, "Stand veraltet")
    action = cmd.action
    if state.status == "ended" and action not in ("new", "reset", "restore", "snapshot"):
        raise HTTPException(409, "Lauf beendet")
    try:
        match action:
            case "new":
                state = State.create(scenario(), cmd.seed)
            case "reset":
                state = State.create(state.initial, state.seed)
            case "start":
                state.status = "running"
            case "pause":
                state.status = "paused"
            case "end":
                state.status = "ended"
            case "step":
                if state.status != "paused":
                    raise HTTPException(409, "Zuerst pausieren")
                state.advance(1)
            case "speed":
                state.speed = cmd.speed
            case "restore":
                state = store.load(cmd.snapshot)
                state.status = "paused"
            case "edit":
                if state.status != "paused" or not cmd.scene:
                    raise HTTPException(409, "Bearbeitung nur in Pause")
                state.scene = cmd.scene
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    state.revision = cmd.revision + 1
    store.save(state, action, "admin")
    app.state.world = state
    return state.model_dump(exclude={"initial", "rng"})

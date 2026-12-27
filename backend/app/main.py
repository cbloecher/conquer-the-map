import asyncio
from hashlib import sha256
from contextlib import asynccontextmanager, suppress
import logging
import os
import secrets
import sqlite3
from typing import Literal

from psycopg import Error as PostgresError

from fastapi import Depends, FastAPI, Header, HTTPException, WebSocket, WebSocketDisconnect

from app.store import Store, scenario, training
from engine.battle import Global, Mission, Profile, Route, Side, Weapon, advance as battle_tick, dispatch_package
from engine.world import Model, Name, Rules, Scenario, State


logger = logging.getLogger(__name__)


def retryable_tick_error(error):
    # Retry only failures for which the database rejected the write.
    if isinstance(error, sqlite3.Error):
        code = getattr(error, "sqlite_errorcode", None)
        return code is not None and (code & 0xFF) in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED)
    return error.sqlstate in ("40001", "40P01", "55P03")


async def clock(app):
    loop = asyncio.get_running_loop()
    previous = loop.time()
    remainder = 0.0
    failures = 0
    while True:
        await asyncio.sleep(.025)
        now = loop.time()
        state = app.state.world
        if state.status == "running":
            remainder += (now - previous) * state.speed
            for _ in range(min(10, int(remainder * 10))):
                candidate = state.model_copy(deep=True)
                candidate.advance(1)
                try:
                    app.state.store.save(candidate, "clock")
                except (sqlite3.Error, PostgresError) as error:
                    failures += 1
                    remainder = 0.0
                    if retryable_tick_error(error) and failures < 4:
                        logger.warning("Tick %s konnte nicht gespeichert werden. Neuer Versuch folgt.", candidate.tick)
                        await asyncio.sleep(.2)
                    else:
                        logger.exception("Spieluhr bei Tick %s wegen Speicherfehler pausiert", state.tick)
                        paused = state.model_copy(update={"status": "paused"})
                        app.state.world = paused
                    now = loop.time()
                    break
                failures = 0
                app.state.world = state = candidate
                remainder -= .1
                if state.status == "ended":
                    break
        else:
            remainder = 0
            failures = 0
        previous = now


@asynccontextmanager
async def lifespan(app):
    app.state.store = Store()
    app.state.world = app.state.store.load()
    # Recover old journals under their original rules before enabling HQ fire.
    battle = app.state.world.battle
    if battle and (not battle.hq_pool_fire or not battle.exhaustion_rule):
        battle.hq_pool_fire = True
        battle.exhaustion_rule = True
        app.state.store.save(app.state.world, "activate current battle rules")
    app.state.task = asyncio.create_task(clock(app))
    try:
        yield
    finally:
        app.state.task.cancel()
        with suppress(asyncio.CancelledError):
            await app.state.task
        app.state.store.db.close()


app = FastAPI(lifespan=lifespan)


def token_digest(token):
    return sha256(token.encode()).hexdigest()


async def identity(authorization: str = Header("")):
    roles = {"reader": "CTM_READER_TOKEN", "editor": "CTM_EDITOR_TOKEN",
             "developer": "CTM_ADMIN_TOKEN", "blue": "CTM_BLUE_TOKEN", "red": "CTM_RED_TOKEN"}
    matches = [role for role, key in roles.items()
               if (token := os.getenv(key)) and
               secrets.compare_digest(authorization.encode(), f"Bearer {token}".encode())]
    if authorization.startswith("Bearer ") and (lobby := current_lobby()):
        digest = token_digest(authorization[7:])
        matches.extend(side for side, seat in lobby["seats"].items()
                       if secrets.compare_digest(seat["token_digest"], digest))
    if len(matches) != 1:
        raise HTTPException(403, "Eindeutiger Adminzugang erforderlich")
    return matches[0]


def admin(role=Depends(identity)):
    if role not in ("reader", "editor", "developer"):
        raise HTTPException(403, "Adminzugang erforderlich")
    return role


def developer(role=Depends(admin)):
    if role != "developer":
        raise HTTPException(403, "Entwicklerrolle erforderlich")
    return role


class Draft(Model):
    name: Name
    rules: Rules


@app.post("/api/admin/rules", status_code=201)
async def save_rules(draft: Draft, role=Depends(admin)):
    if role not in ("editor", "developer"):
        raise HTTPException(403, "Keine Schreibberechtigung")
    return {"id": app.state.store.draft(draft.name, draft.rules, role)}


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
    action: Literal["start", "pause", "step", "end", "reset", "speed", "snapshot", "restore", "edit", "new", "activate", "training", "weapons", "skin"]
    revision: int
    skin: Literal["modern-military", "modern-military-3d", "contrast"] | None = None
    weapons: dict[str, Weapon] | None = None
    river: bool = False
    economy: bool = False
    scripted: bool = False
    speed: Literal[1, 2, 4] = 1
    seed: int = 42
    snapshot: int = 0
    version: int | None = None
    scene: Scenario | None = None


@app.get("/api/admin")
async def history(role=Depends(admin)):
    store = app.state.store
    return {"role": role, "versions": store.versions(), "snapshots": store.query("SELECT id,tick FROM journal WHERE action='snapshot' ORDER BY id DESC").fetchall(),
            "events": store.query("SELECT action,tick,actor FROM journal WHERE actor<>'system' ORDER BY id DESC LIMIT 10").fetchall()}


@app.get("/api/admin/routes")
async def routes(role=Depends(admin)):
    state = app.state.world.model_copy(deep=True)
    diagnostics = {}
    if state.battle and state.status != "ended":
        battle_tick(state, diagnostics)
    return {"tick": state.tick, "units": diagnostics}


@app.post("/api/admin")
async def command(cmd: Command, role=Depends(developer)):
    store = app.state.store
    state = app.state.world.model_copy(deep=True)
    if cmd.revision != state.revision:
        raise HTTPException(409, "Stand veraltet")
    action = cmd.action
    previous_skin = state.skin
    if state.battle and action in ("edit", "activate"):
        raise HTTPException(409, "Szenario im Gefecht gesperrt")
    if state.status == "ended" and action not in ("training", "new", "reset", "restore", "snapshot", "skin"):
        raise HTTPException(409, "Lauf beendet")
    try:
        match action:
            case "skin":
                if cmd.skin is None:
                    raise ValueError("Skinset auswählen")
                state.skin = cmd.skin
            case "weapons":
                if not state.battle or state.status != "paused":
                    raise HTTPException(409, "Nur in einem pausierten Gefecht verfügbar")
                current = state.battle.weapons
                if not cmd.weapons or set(cmd.weapons) != set(current):
                    raise ValueError("Alle Angreifertypen angeben")
                for key, weapon in cmd.weapons.items():
                    if set(weapon.damage) != set(current[key].damage):
                        raise ValueError(f"Unvollständige Zielmatrix für {key}")
                state.battle.weapons = cmd.weapons
            case "training":
                state = training(cmd.seed, cmd.scripted, cmd.river, cmd.economy)
            case "new":
                state = State.create(scenario(), cmd.seed)
            case "reset":
                state = training(state.seed, state.battle.scripted, any(t.kind == "river" for t in state.initial.terrain), state.battle.economy is not None) if state.battle else State.create(state.initial, state.seed)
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
                if state.battle:
                    state.battle.hq_pool_fire = True
                    state.battle.exhaustion_rule = True
            case "activate":
                if state.status != "paused" or cmd.version is None:
                    raise HTTPException(409, "Version auswählen und zuerst pausieren")
                state.scene.rules = store.rules(cmd.version)
                state.rule_version = cmd.version
                action = f"activate #{cmd.version}"
            case "edit":
                if state.status != "paused" or not cmd.scene:
                    raise HTTPException(409, "Bearbeitung nur in Pause")
                if cmd.scene.rules != state.scene.rules:
                    raise HTTPException(409, "Regeln separat als Version aktivieren")
                if any(not obj.hp for obj in cmd.scene.objects.values()):
                    raise HTTPException(422, "HQ muss aktiv sein")
                state.scene = cmd.scene
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    if action in ("training", "new", "reset"):
        state.skin = previous_skin
    state.revision = cmd.revision + 1
    if state.battle and action in ("training", "reset", "restore"):
        state.battle.event_generation = state.revision
        state.battle.events.clear()
    store.save(state, action, role)
    app.state.world = state
    return state.model_dump(exclude={"initial", "rng"})


class LobbyJoin(Model):
    name: Name
    side: Side
    start: bool = False


def active_game(state):
    return state.battle is not None and not state.battle.scripted and state.status != "ended"


def current_lobby():
    state = app.state.world
    lobby = app.state.store.lobby()
    if active_game(state) and lobby and lobby.get("generation") == state.battle.event_generation:
        return lobby
    return None


@app.get("/api/lobby")
async def public_lobby():
    state = app.state.world
    lobby = current_lobby()
    return {
        "game": state.status if active_game(state) else None,
        "game_id": state.battle.event_generation if active_game(state) else None,
        "seats": {side: seat["name"] for side, seat in (lobby["seats"].items() if lobby else [])},
    }


@app.post("/api/lobby/join", status_code=201)
async def claim_seat(cmd: LobbyJoin):
    store = app.state.store
    old = app.state.world
    active = active_game(old)
    if cmd.start == active:
        raise HTTPException(409, "Spielübersicht aktualisieren")
    state = old
    if cmd.start:
        state = training(old.seed, economy=True)
        state.skin = old.skin
        state.status = "running"
        state.revision = old.revision + 1
        state.battle.event_generation = state.revision
    lobby = current_lobby() or {"generation": state.battle.event_generation, "seats": {}}
    if cmd.side in lobby["seats"]:
        raise HTTPException(409, "Dieser Platz ist bereits vergeben")
    token = secrets.token_urlsafe(32)
    lobby["seats"][cmd.side] = {"name": cmd.name, "token_digest": token_digest(token)}
    if cmd.start:
        store.start_lobby_game(old, state, lobby)
        app.state.world = state
    else:
        store.save_lobby(lobby)
    return {"side": cmd.side, "name": cmd.name, "token": token, "game_id": state.battle.event_generation}


@app.post("/api/lobby/leave")
async def release_seat(authorization: str = Header("")):
    lobby = current_lobby()
    if lobby and authorization.startswith("Bearer "):
        digest = token_digest(authorization[7:])
        for side, seat in list(lobby["seats"].items()):
            if secrets.compare_digest(seat["token_digest"], digest):
                del lobby["seats"][side]
                app.state.store.save_lobby(lobby)
                break
    return {"ok": True}


@app.get("/api/party")
async def player_party(role=Depends(identity)):
    if role not in ("blue", "red"):
        raise HTTPException(403, "Partei-Token erforderlich")
    lobby = current_lobby()
    seat = lobby["seats"].get(role) if lobby else None
    if seat:
        return {"side": role, "name": seat["name"]}
    return {"side": role}


class BattleCommand(Model):
    side: Side
    revision: int
    generation: int | None = None


class Deployment(BattleCommand):
    kind: str | None = None
    count: int | None = None
    package: dict[str,int] | None = None
    resource: int | None = None
    escort: str | None = None
    mission: Mission
    route: Route = "direct"
    source: str | None = None
    profile: Profile = "defensive"
    points: list[list[int]] = []


class GlobalCommand(BattleCommand):
    command: Global


class ProductionCommand(BattleCommand):
    kind: str
    count: int


def apply_command(cmd, role):
    if role not in (cmd.side, "developer"):
        raise HTTPException(403, "Kein Zugriff auf diese Partei")
    state = app.state.world.model_copy(deep=True)
    if not state.battle or state.status != "running" or state.battle.scripted:
        raise HTTPException(409, "Manuelles Gefecht starten")
    if cmd.generation is not None and cmd.generation != state.battle.event_generation:
        raise HTTPException(409, "Das Gefecht wurde gewechselt")
    if cmd.revision != state.revision:
        raise HTTPException(409, {"revision": state.revision, "generation": state.battle.event_generation})
    try:
        if isinstance(cmd, ProductionCommand):
            action = "produce"
            if not state.battle.economy:
                raise ValueError("Produktion nur im Wirtschaftsgefecht")
            state.battle.economy.enqueue(cmd.side, cmd.kind, cmd.count)
        elif isinstance(cmd, GlobalCommand):
            action = cmd.command
            if action=="resume":
                state.battle.overrides.pop(cmd.side,None)
            else:
                state.battle.overrides[cmd.side] = action
        else:
            action = cmd.mission
            package = cmd.package
            if package is None and cmd.kind and cmd.count is not None:
                package = {cmd.kind:cmd.count}
            elif package is None or cmd.kind is not None or cmd.count is not None:
                raise ValueError("Genau ein Paket angeben")
            dispatch_package(state,cmd.side,package,cmd.mission,cmd.route,cmd.source,cmd.profile,cmd.points,cmd.escort,cmd.resource)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    state.revision += 1
    app.state.store.save(state, action, cmd.side)
    app.state.world = state
    return {"revision": state.revision}


@app.post("/api/orders")
async def deploy(cmd: Deployment, role=Depends(identity)):
    return apply_command(cmd,role)


@app.post("/api/global")
async def global_order(cmd: GlobalCommand, role=Depends(identity)):
    return apply_command(cmd,role)

@app.post("/api/production")
async def production(cmd: ProductionCommand, role=Depends(identity)):
    return apply_command(cmd, role)

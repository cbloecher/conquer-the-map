"""One sandbox writer. Automatic checkpoints and manual saves share the journal."""
import json
import logging
import os
from pathlib import Path
import sqlite3

from engine.world import Rules, Scenario, State

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[2]


def scenario():
    return Scenario.model_validate_json((ROOT / "scenarios/p0.json").read_text())


def training(seed, scripted=False, river=False, economy=False):
    from engine.battle import Battle
    from engine.world import Kind, Terrain
    scene = scenario()
    scene.objects = {i: o for i, o in scene.objects.items() if o.kind == "base"}
    scene.packs[scene.pack].types["gun"] = Kind(name="Artillerie", symbol="artillery", hp=115)
    if river:
        scene.terrain.extend(Terrain(kind="river", x=x, y=500, radius=24)
                             for x in (*range(0, 241, 40), *range(360, 601, 40)))
    state = State.create(scene, seed)
    state.battle = Battle.model_validate_json((ROOT / "scenarios/p1.json").read_text())
    state.battle.scripted = scripted
    state.battle.hq_pool_fire = True
    state.battle.exhaustion_rule = True
    if economy:
        from engine.battle import Weapon
        from engine.economy import Economy, Recipe
        scene = state.scene
        kind = Kind(name="Sammler", symbol="collector", hp=90)
        for config in (state.initial, scene):
            config.packs[config.pack].types["collector"] = kind
        battle = state.battle
        for weapon in battle.weapons.values():
            weapon.damage["collector"] = weapon.damage["rifle"]
        battle.weapons["collector"] = Weapon(speed=4, reach=1, cooldown=10, accuracy=0, damage={})
        for side in ("blue", "red"):
            battle.pool[f"{side}_collector"] = "collector"
        battle.economy = Economy(
            stock={"blue": 0, "red": 0},
            sources={i: 120 for i, t in enumerate(scene.terrain) if t.kind == "source"},
            recipes={name: Recipe(cost=cost, ticks=ticks) for name, cost, ticks in
                     (("rifle", 10, 50), ("armor", 25, 100), ("gun", 30, 120), ("collector", 15, 60))},
            queue={"blue": [], "red": []},
        )
    return state


class Store:
    def __init__(self, url=None):
        url = url or os.getenv("DATABASE_URL", "sandbox.sqlite")
        self.pg = url.startswith("postgresql://")
        if self.pg:
            import psycopg
            self.db = psycopg.connect(url, autocommit=True)
            if not self.db.execute("SELECT pg_try_advisory_lock(84001)").fetchone()[0]:
                self.db.close()
                raise RuntimeError("Sandbox bereits aktiv")
        else:
            self.db = sqlite3.connect(url, check_same_thread=False, isolation_level=None)
        for migration in ("001.sql", "002.sql", "003.sql"):
            sql = Path(__file__).with_name(migration).read_text()
            if self.pg:
                sql = sql.replace("INTEGER PRIMARY KEY", "BIGSERIAL PRIMARY KEY")
            self.db.execute(sql)

    def lobby(self):
        row = self.query("SELECT payload FROM lan_lobby WHERE id=1").fetchone()
        return json.loads(row[0]) if row else None

    def save_lobby(self, lobby):
        self.query("""INSERT INTO lan_lobby (id, payload) VALUES (1, ?)
                   ON CONFLICT (id) DO UPDATE SET payload=excluded.payload""", json.dumps(lobby))

    def start_lobby_game(self, previous, state, lobby):
        if self.pg:
            with self.db.transaction():
                self.save(previous, "snapshot", "system")
                self.save(state, "lobby start")
                self.save_lobby(lobby)
            return
        self.db.execute("BEGIN")
        try:
            self.save(previous, "snapshot", "system")
            self.save(state, "lobby start")
            self.save_lobby(lobby)
        except Exception:
            self.db.rollback()
            raise
        self.db.commit()

    def draft(self, name, rules, author):
        return self.query("""INSERT INTO rule_versions(name, payload, author)
                          VALUES (?, ?, ?) RETURNING id""",
                          name, rules.model_dump_json(), author).fetchone()[0]

    def versions(self):
        rows = self.query("SELECT id,name,payload,author FROM rule_versions ORDER BY id DESC")
        return [dict(id=i, name=n, rules=Rules.model_validate_json(payload), author=a)
                for i, n, payload, a in rows]

    def rules(self, version):
        if version == 0:
            return Rules()
        row = self.query("SELECT payload FROM rule_versions WHERE id=?", version).fetchone()
        if not row:
            raise ValueError("Unbekannte Regelversion")
        return Rules.model_validate_json(row[0])

    def query(self, sql, *args):
        return self.db.execute(sql.replace("?", "%s") if self.pg else sql, args)

    def save(self, state, action, actor="system"):
        # Tick entries need only the absolute step number between checkpoints.
        full = action != "clock" or state.tick % 300 == 0
        self.query("""INSERT INTO journal(tick, action, actor, payload, checksum)
                   VALUES (?, ?, ?, ?, ?)""", state.tick, action, actor,
                   state.model_dump_json() if full else None, state.digest())

    def load(self, snapshot=None):
        sql = "SELECT payload, checksum FROM journal WHERE payload IS NOT NULL"
        if snapshot is not None:
            row = self.query(sql + " AND action='snapshot' AND id=?", snapshot).fetchone()
            if not row:
                raise ValueError("Snapshot fehlt")
        else:
            row = self.query(sql + " ORDER BY id DESC LIMIT 1").fetchone()
            if not row:
                state = State.create(scenario(), 42)
                self.save(state, "init")
                return state
        state = State.model_validate_json(row[0])
        checksum = row[1]
        if state.digest() != checksum:
            raise RuntimeError("Snapshot beschädigt")
        if snapshot is None:
            tick, checksum = self.query("SELECT tick, checksum FROM journal ORDER BY id DESC LIMIT 1").fetchone()
            replay = state.model_copy(deep=True)
            replay.advance(tick - state.tick)
            if replay.digest() == checksum:
                return replay
            # Keep the verified checkpoint and start a new journal tail.
            state.status = "paused"
            lost_ticks = tick - state.tick
            message = f"Wiederherstellung bei Tick {state.tick} · {lost_ticks} Ticks verworfen"
            self.save(state, message, "recovery")
            logger.warning("%s (Nachspielen stimmt nicht mit dem Journal überein)", message)
        return state

"""One sandbox writer. Automatic checkpoints and manual saves share the journal."""
import os
from pathlib import Path
import sqlite3

from engine.world import Scenario, State

ROOT = Path(__file__).resolve().parents[2]


def scenario():
    return Scenario.model_validate_json((ROOT / "scenarios/p0.json").read_text())


class Store:
    def __init__(self, url=None):
        url = url or os.getenv("DATABASE_URL", "sandbox.sqlite")
        self.pg = url.startswith("postgresql://")
        if self.pg:
            import psycopg
            self.db = psycopg.connect(url, autocommit=True)
            if not self.db.execute("SELECT pg_try_advisory_lock(84001)").fetchone()[0]:
                raise RuntimeError("Sandbox bereits aktiv")
        else:
            self.db = sqlite3.connect(url, check_same_thread=False, isolation_level=None)
        sql = Path(__file__).with_name("001.sql").read_text()
        self.db.execute(sql.replace("INTEGER PRIMARY KEY", "BIGSERIAL PRIMARY KEY") if self.pg else sql)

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
            state.advance(tick - state.tick)
            if state.digest() != checksum:
                raise RuntimeError("Wiederherstellung fehlgeschlagen")
        return state

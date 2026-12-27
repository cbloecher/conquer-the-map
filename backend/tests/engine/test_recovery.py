from app.store import Store, scenario
from engine.world import State


def test_recovery_pauses_at_verified_checkpoint_after_rule_change(tmp_path, monkeypatch):
    path = str(tmp_path / "recovery.sqlite")
    store = Store(path)
    state = State.create(scenario(), 42)
    state.status = "running"
    state.advance(20)
    store.save(state, "snapshot")
    state.advance(60)
    store.save(state, "clock")
    store.db.close()

    original = State.advance

    def changed_rules(self, count):
        original(self, count)
        self.rng += 1

    monkeypatch.setattr(State, "advance", changed_rules)
    store = Store(path)
    recovered = store.load()
    assert recovered.tick == 20
    assert recovered.status == "paused"
    assert store.query("SELECT action,actor FROM journal ORDER BY id DESC LIMIT 1").fetchone() == (
        "Wiederherstellung bei Tick 20 · 60 Ticks verworfen", "recovery",
    )
    monkeypatch.setattr(State, "advance", original)
    assert store.load() == recovered
    store.db.close()

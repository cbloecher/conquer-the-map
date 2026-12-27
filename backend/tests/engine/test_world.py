from app.store import Store, scenario
from engine.world import State


def test_replay(tmp_path):
    path = str(tmp_path / "test.sqlite")
    store = Store(path)
    state = store.load()
    state.advance(300)
    store.save(state, "snapshot")
    state.advance(210)
    store.save(state, "clock")
    store.db.close()
    store = Store(path)
    recovered = store.load()
    recovered.advance(90)
    restored = store.load(2)
    restored.advance(300)
    direct = State.create(scenario(), 42)
    direct.advance(600)
    assert recovered == restored == direct
    assert direct.digest() == "2fc2955736bd79f23df5497d5f20e841a13cf984d50d5b78fd6d23f4ade27c61"
    other = State.create(scenario(), 43)
    other.advance(600)
    assert other.scene != direct.scene

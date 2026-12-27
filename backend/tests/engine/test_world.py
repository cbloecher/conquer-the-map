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


def test_symbols_and_rules():
    import json
    from pathlib import Path
    from typing import get_args
    from engine.world import Kind
    folder = Path(__file__).resolve().parents[3] / "web/public/art/modern-military"
    if folder.exists():
        manifest = json.loads((folder / "manifest.json").read_text())
        assert all((folder / art["src"]).is_file() for art in manifest.values())
        assert set(get_args(Kind.model_fields["symbol"].annotation)) == {
            k for k, art in manifest.items() if not art["src"].startswith("terrain/")
        }
    world = State.create(scenario(), 42)
    world.scene.rules.patrol_interval = 3
    world.scene.rules.patrol_step = 11
    x = world.scene.objects["scout_blue"].x
    world.advance(3)
    assert abs(world.scene.objects["scout_blue"].x - x) == 11
    assert State.model_validate_json(world.model_dump_json()) == world

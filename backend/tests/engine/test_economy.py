from app.store import training
from engine.battle import dispatch_package


def test_collect_produce_and_deploy():
    state = training(42, economy=True)
    battle = state.battle
    economy = battle.economy
    start = sum(economy.sources.values())
    economy.enqueue("blue", "rifle", 1)
    state.advance(1)
    assert economy.queue["blue"][0].finishes is None
    dispatch_package(state, "blue", {"collector": 1}, "collect", resource=6)
    state.advance(140)
    snapshot = type(state).model_validate_json(state.model_dump_json())
    state.advance(700)
    snapshot.advance(700)
    assert snapshot.digest() == state.digest()
    assert economy.sources[6] == 0
    assert economy.stock["blue"] + sum(economy.sources.values()) + 10 == start
    assert battle.pool["blue_p1"] == "rifle"
    dispatch_package(state, "blue", {"rifle": 4}, "hill")
    assert state.scene.objects["blue_p1"].kind == "rifle"


def test_affordable_order_can_start():
    state = training(42, economy=True)
    economy = state.battle.economy
    economy.enqueue("blue", "armor", 1)
    economy.enqueue("blue", "rifle", 1)
    economy.stock["blue"] = 10
    state.advance(1)
    assert economy.queue["blue"][0].kind == "rifle"
    assert economy.stock["blue"] == 0
    state.advance(50)
    assert economy.queue["blue"][0].finishes is None
    assert state.battle.pool["blue_p1"] == "rifle"

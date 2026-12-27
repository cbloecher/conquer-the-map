import pytest
from app.store import Store, training
from engine.battle import clear, dispatch, distance, position, target, waypoint


def test_replay_and_snapshot(tmp_path):
    a = training(42, True)
    a.advance(110)
    db = Store(str(tmp_path / "battle.sqlite"))
    db.save(a, "snapshot")
    a.advance(30)
    db.save(a, "clock")
    b = db.load()
    assert b == a
    b.advance(600)
    a.advance(600)
    direct = training(42, True)
    direct.advance(740)
    assert a == b == direct
    assert a.battle.log
    assert a.status == "ended" or a.tick == 740
    db.db.close()


def test_paths():
    obstacles = ((300,400,60),)
    start, goal = (300,530),(300,230)
    assert not clear(start,goal,obstacles)
    via = waypoint(start,goal,obstacles)
    assert via and via != goal and clear(start,via,obstacles)
    assert waypoint(start,goal,((300,400,380),)) is None


def test_split_recall_and_pool():
    state = training(42)
    dispatch(state,"blue","rifle",3,"attack","west")
    state.advance(20)
    unit = state.scene.objects["blue_1"]
    unit.hp = 63
    dispatch(state,"blue","rifle",1,"recall","direct","1")
    assert state.battle.orders["1"].members == ["blue_2","blue_3"]
    assert state.battle.orders["2"].members == ["blue_1"]
    with pytest.raises(ValueError):
        dispatch(state,"red","rifle",1,"hill","direct","1")
    state.advance(60)
    assert "blue_1" in state.battle.pool
    dispatch(state,"blue","rifle",1,"hill","direct")
    assert state.scene.objects["blue_1"].hp == 63


def duel():
    state = training(42)
    for side in ("blue","red"):
        dispatch(state,side,"rifle",1,"hill","direct")
    blue, red = (state.scene.objects[s+"_1"] for s in ("blue","red"))
    return state,blue,red


def test_simultaneous_and_hill():
    state,blue,red = duel()
    blue.y, red.y = 430,370
    state.battle.weapons["rifle"].accuracy = 100
    state.advance(1)
    assert state.battle.hill == "umkämpft"
    assert blue.hp == red.hp == 75
    state.advance(27)
    assert set(state.scene.objects) == {"hq_blue","hq_red"}
    assert state.battle.hill == "neutral"


def test_matrix_and_line_of_fire():
    state, blue, red = duel()
    blue.y, red.y = 430,370
    rocks = ((300,400,16),)
    direct = state.battle.weapons["rifle"]
    indirect = state.battle.weapons["gun"]
    assert target(state.scene.objects,blue,direct,rocks) is None
    assert target(state.scene.objects,blue,indirect,rocks) == "red_1"
    red.y = 380
    assert target(state.scene.objects,blue,indirect,rocks) is None
    dispatch(state,"red","armor",1,"attack","direct")
    armor = state.scene.objects["red_4"]
    armor.y = 355
    assert target(state.scene.objects,blue,direct,()) == "red_1"
    direct.damage["armor"] = 50
    assert target(state.scene.objects,blue,direct,()) == "red_4"


def test_enemy_collision():
    state,blue,red = duel()
    state.battle.weapons["rifle"].reach = 1
    for order in state.battle.orders.values():
        order.mission = "attack"
    for _ in range(120):
        state.advance(1)
        assert distance(position(blue),position(red)) >= 34


def test_mixed_package_split_and_invalid():
    from engine.battle import dispatch_package
    state = training(23)
    initial = state.digest()
    for package in ({"armor":1,"rifle":10},{"armor":-1},{"x":1},{}):
        with pytest.raises(ValueError):
            dispatch_package(state,"blue",package,"hill")
        assert state.digest()==initial
    dispatch_package(state,"blue",{"armor":2,"rifle":2},"attack")
    state.advance(5)
    objects = state.scene.model_copy(deep=True)
    dispatch_package(state,"blue",{"armor":1,"rifle":1},"hill",source="1")
    assert state.scene==objects
    assert set(state.battle.orders["2"].members)=={"blue_1","blue_4"}
    assert set(state.battle.orders["1"].members)=={"blue_2","blue_5"}


def test_patrol_restore_and_override():
    from engine.battle import dispatch_package
    state = training(42)
    points = [[300,580],[300,490]]
    dispatch_package(state,"blue",{"rifle":1},"patrol",points=points)
    state.advance(22)
    order = state.battle.orders["1"]
    assert order.progress["blue_1"]==1
    state.battle.overrides["blue"]="retreat"
    state.advance(50)
    assert order.progress["blue_1"]==1
    assert state.scene.objects["blue_1"].y>=657
    restored = type(state).model_validate_json(state.model_dump_json())
    for game in (state,restored):
        game.battle.overrides.clear()
        game.advance(45)
        assert game.battle.orders["1"].progress["blue_1"]==0
    assert restored.digest()==state.digest()


def test_waypoint_validation():
    from engine.battle import dispatch_package
    state = training(42)
    for points in ([[300,400]],[[125,320],[220,400]],[[300,95],[220,400]],
                   [[1,2],[4,5]],[[60,200]]*2,[[500,400],[100,200]]*7):
        with pytest.raises(ValueError):
            dispatch_package(state,"red",{"gun":1},"patrol",points=points)
    assert not state.battle.orders


def test_profiles():
    state, blue, red = duel()
    blue.y,red.y=530,450
    state.battle.orders["1"].profile="mission"
    state.advance(1)
    assert blue.y<530 and red.y==450
    state, blue, red = duel()
    blue.x,blue.y=300,500
    red.x,red.y=180,500
    state.battle.orders["1"].profile="aggressive"
    state.advance(1)
    assert blue.x<300 and blue.y==500
    state,blue,red=duel()
    blue.y,red.y=600,500
    state.battle.orders["1"].profile="avoid"
    state.advance(12)
    assert blue.x!=300


def test_escort_follows_and_returns(tmp_path):
    from engine.battle import dispatch_package
    state = training(42)
    dispatch(state, "blue", "armor", 1, "hill", "direct")
    state.advance(40)
    dispatch_package(state, "blue", {"rifle":1}, "escort", escort="blue_4")
    state.advance(85)
    objects = state.scene.objects
    assert distance(position(objects["blue_1"]),position(objects["blue_4"])) <= 52
    db = Store(str(tmp_path / "escort.sqlite"))
    db.save(state, "snapshot")
    assert db.load() == state
    db.db.close()
    dispatch(state, "blue", "armor", 1, "recall", "direct", "1")
    state.advance(160)
    assert {"blue_1","blue_4"} <= set(state.battle.pool)
    assert not state.battle.orders


def test_escort_validation_and_loss():
    from engine.battle import dispatch_package
    state, blue, red = duel()
    blue.y, red.y = 430,370
    for target_id in ("hq_blue", "missing", "red_1"):
        with pytest.raises(ValueError):
            dispatch_package(state, "blue", {"armor":1}, "escort", escort=target_id)
    dispatch_package(state, "blue", {"armor":1}, "escort", escort="blue_1")
    initial = state.digest()
    for target_id in ("blue_1","blue_4"):
        with pytest.raises(ValueError):
            dispatch_package(state,"blue",{"rifle":1},"escort",source="1",escort=target_id)
        assert state.digest() == initial
    state.battle.weapons["rifle"].accuracy = 100
    blue.hp = 1
    state.advance(1)
    assert state.battle.orders["3"].mission == "recall"
    assert state.battle.orders["3"].escort is None


def test_damage_spread_and_cooldown():
    state,blue,red = duel()
    blue.y,red.y = 430,370
    weapon = state.battle.weapons["rifle"]
    weapon.accuracy = 100
    weapon.spread = 20
    repeat = state.model_copy(deep=True)
    state.advance(1)
    assert 70 <= red.hp <= 80 and 70 <= blue.hp <= 80
    assert (red.hp,blue.hp) != (75,75)
    state.advance(weapon.cooldown-1)
    assert len(state.battle.log)==2
    state.advance(1)
    assert len(state.battle.log)==4
    repeat.advance(weapon.cooldown+1)
    assert state==repeat


def test_moving_fire_and_stable_target():
    state,blue,red = duel()
    blue.y,red.y = 490,410
    state.battle.orders["1"].profile = "mission"
    rifle = state.battle.weapons["rifle"]
    rifle.accuracy = 100
    state.advance(1)
    assert red.hp==100 and blue.y<490
    rifle.moving_fire = True
    state.advance(1)
    assert red.hp==75
    dispatch(state,"red","rifle",1,"hill","direct")
    other = state.scene.objects["red_2"]
    other.x,other.y = red.x,red.y
    assert target(dict(reversed(state.scene.objects.items())),blue,rifle,())=="red_1"


def test_simultaneous_hq_loss():
    state,blue,red = duel()
    blue.y,red.y = 150,650
    weapon = state.battle.weapons["rifle"]
    weapon.accuracy = 100
    weapon.damage["base"] = 1000
    state.advance(1)
    assert state.status=="ended" and state.battle.winner=="unentschieden"
    assert type(state).model_validate_json(state.model_dump_json())==state


def test_blocked_passage_reopens():
    from engine.world import Terrain
    state = training(42)
    dispatch(state, "blue", "rifle", 1, "hill", "direct")
    scene = state.scene
    original = list(scene.terrain)
    scene.terrain.extend(Terrain(kind="rock", x=x, y=525, radius=60)
                         for x in range(0,601,100))
    unit = scene.objects["blue_1"]
    start = position(unit)
    state.advance(5)
    assert position(unit)==start and state.battle.blocked==["blue_1"]
    scene.terrain = original + [t for t in scene.terrain[len(original):] if t.x!=300]
    state.advance(70)
    assert unit.y<=442 and state.battle.hill=="blue" and not state.battle.blocked


def test_friendly_in_bottleneck_does_not_change_trajectory():
    from engine.world import Terrain
    state = training(42)
    dispatch(state, "blue", "rifle", 1, "attack", "direct")
    state.scene.objects["blue_1"].y = 520
    state.scene.terrain.extend(Terrain(kind="rock", x=x, y=440, radius=40)
                               for x in (240,360))
    alone = state.model_copy(deep=True)
    dispatch(state, "blue", "armor", 1, "hill", "direct")
    friend = state.scene.objects["blue_4"]
    friend.x,friend.y = 300,440
    for tick in range(1,41):
        state.advance(1)
        alone.advance(1)
        actual = position(state.scene.objects["blue_1"])
        assert actual == position(alone.scene.objects["blue_1"])
        assert actual == (300,520-4*tick)
        assert not state.battle.blocked
    assert position(friend)==(300,440)


def test_friendly_units_never_close_hq_exits():
    from engine.world import Entity
    state = training(42)
    for i, x in enumerate((190,245,300,355,410)):
        for y in (650,700,755):
            if (x,y)!=(300,700):
                state.scene.objects[f"guard_{i}_{y}"] = Entity(side="blue",kind="armor",hp=240,x=x,y=y)
    dispatch(state,"blue","rifle",3,"attack","direct")
    assert len(state.battle.orders["1"].members)==3
    for obj in state.scene.objects.values():
        if obj.kind=="armor":
            obj.side="red"
    with pytest.raises(ValueError,match="blockiert"):
        dispatch(state,"blue","gun",1,"attack","direct")


def test_river_blocks_movement_but_allows_direct_fire():
    state = training(42, river=True)
    dispatch(state, "blue", "rifle", 1, "attack", "direct")
    dispatch(state, "red", "rifle", 1, "attack", "direct")
    blue = state.scene.objects["blue_1"]
    red = state.scene.objects["red_1"]
    blue.x, blue.y = 240, 544
    red.x, red.y = 240, 456
    rifle = state.battle.weapons["rifle"]
    rifle.accuracy = 100
    state.advance(1)
    assert blue.hp == red.hp == 75
    rifle.damage["rifle"] = 0
    red.x, red.y = 570, 160
    state.battle.orders["2"].mission = "patrol"
    state.battle.orders["2"].points = [[570, 160], [570, 200]]
    state.advance(110)
    assert blue.y < 500


def test_type_radius_changes_clearance():
    from engine.battle import dispatch_package
    state = training(42)
    state.battle.weapons["armor"].radius = 24
    state.battle.weapons["rifle"].radius = 12
    point = [[190, 320]]  # 65 units from the centre of a 48-unit rock
    with pytest.raises(ValueError, match="Fels"):
        dispatch_package(state, "blue", {"armor": 1}, "hill", points=point)
    dispatch_package(state, "blue", {"rifle": 1}, "hill", points=point)


def test_preview_explains_target_choice():
    from engine.battle import advance
    state, blue, red = duel()
    blue.y, red.y = 430, 370
    diagnostics = {}
    advance(state, diagnostics)
    assert diagnostics["blue_1"]["shot"] == (
        "red_1 · 25 Matrixschaden · 60.0 Abstand · Gleichstand nach ID"
    )


def test_structured_events_and_replay():
    state, blue, red = duel()
    blue.y, red.y = 430, 370
    weapon = state.battle.weapons["rifle"]
    weapon.accuracy = 0
    state.advance(1)
    events = state.model_dump()["battle"]["events"]
    assert events[0] == {"id": 1, "tick": 1, "type": "shot", "source": "blue_1",
                         "target": "red_1", "from": [300, 430], "to": [300, 370], "damage": 0}
    assert [event["damage"] for event in events] == [0, 0]
    weapon.accuracy = 100
    blue.hp = red.hp = 25
    restored = type(state).model_validate_json(state.model_dump_json())
    for game in (state, restored):
        game.advance(weapon.cooldown)
    assert restored == state
    events = state.model_dump()["battle"]["events"]
    assert [e["id"] for e in events] == list(range(1, 7))
    assert [e["damage"] for e in events[2:4]] == [25, 25]
    assert {e["target"]: e["at"] for e in events[4:]} == {
        "red_1": [300, 370], "blue_1": [300, 430]}
    state.advance(20)
    assert state.battle.events == []
    assert state.battle.event_sequence == 6


def test_hq_pool_fires_without_deployment():
    state = training(42)
    battle = state.battle
    dispatch(state, "red", "rifle", 1, "attack", "direct")
    enemy = state.scene.objects["red_1"]
    enemy.x, enemy.y = 300, 640
    battle.pool = {"blue_1": "rifle"}
    battle.weapons["rifle"].accuracy = 100
    battle.overrides["blue"] = "stop"
    state.advance(1)
    assert enemy.hp == 75
    assert battle.pool == {"blue_1": "rifle"}
    assert "blue_1" not in state.scene.objects
    shot = next(event for event in battle.events if event.type == "shot" and event.source == "blue_1")
    assert shot.from_ == [300,705]
    ready = battle.ready["blue_1"]
    state.advance(1)
    assert enemy.hp == 75
    battle.overrides.clear()
    dispatch(state, "blue", "rifle", 1, "hill", "direct")
    assert battle.ready["blue_1"] == ready


def test_hq_pool_cannot_fire_after_hq_shutdown():
    state = training(42)
    dispatch(state, "red", "rifle", 1, "attack", "direct")
    state.scene.objects["red_1"].y = 640
    state.scene.objects["hq_blue"].hp = 0
    state.advance(1)
    assert not any(e.type == "shot" and e.source.startswith("blue_") for e in state.battle.events)


def test_mission_infantry_fires_when_enemy_blocks_hill_route():
    state, blue, red = duel()
    blue.y, red.y = 440, 404
    state.battle.pool.clear()
    state.battle.orders["1"].mission = "attack"
    state.battle.orders["1"].profile = "mission"
    state.battle.weapons["rifle"].accuracy = 100
    state.advance(1)
    assert blue.y == 440
    assert red.hp == 75
    assert any(event.source == "blue_1" for event in state.battle.events if event.type == "shot")


def test_exhaustion_ends_game_without_hq_loss():
    state = training(42, economy=True)
    state.battle.pool.clear()
    state.advance(1)
    assert state.status == "ended"
    assert state.battle.winner == "unentschieden"
    assert all(unit.hp > 0 for unit in state.scene.objects.values())


def test_stock_or_paid_production_prevents_elimination():
    state = training(42, economy=True)
    state.battle.pool.clear()
    economy = state.battle.economy
    economy.stock["blue"] = economy.stock["red"] = economy.recipes["rifle"].cost
    economy.enqueue("blue", "rifle", 1)
    state.advance(2)
    assert state.status != "ended"
    assert economy.queue["blue"][0].finishes
    assert economy.stock["blue"] == 0
    economy.stock["red"] = 0
    state.advance(1)
    assert state.battle.winner == "blue"

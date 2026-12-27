"""Two-sided training scenario. No wall clock, persistence or network access."""
from collections import Counter
from functools import lru_cache
from heapq import heappop, heappush
from math import hypot
from typing import Literal

from engine.economy import Economy

from pydantic import BaseModel, ConfigDict, Field, model_validator

Side = Literal["blue", "red"]
Mission = Literal["hill", "attack", "recall", "patrol", "escort", "collect"]
Profile = Literal["defensive", "aggressive", "mission", "avoid"]
Global = Literal["retreat", "rally", "stop", "defend", "resume"]
Route = Literal["direct", "west", "east"]


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Weapon(Record):
    damage: dict[str, int]
    reach: int = Field(ge=1, le=1000)
    minimum: int = Field(default=0, ge=0, le=999)
    cooldown: int = Field(ge=1, le=600)
    speed: int = Field(ge=1, le=12)
    radius: int = Field(default=16, ge=8, le=24)
    spread: int = Field(default=0, ge=0, le=100)
    moving_fire: bool = False
    indirect: bool = False
    accuracy: int = Field(ge=0, le=100)

    @model_validator(mode="after")
    def check_values(self):
        if self.minimum > self.reach:
            raise ValueError("Mindestreichweite über Reichweite")
        if any(not 0 <= n <= 100000 for n in self.damage.values()):
            raise ValueError("Schaden außerhalb des Bereichs 0–100000")
        return self


class Order(Record):
    resource: int | None = None
    escort: str | None = None
    side: Side
    mission: Mission
    route: Route
    members: list[str]
    profile: Profile = "defensive"
    points: list[list[int]] = []
    progress: dict[str, int] = {}


class ShotEvent(Record):
    model_config = ConfigDict(serialize_by_alias=True, validate_by_name=True)

    id: int
    tick: int
    type: Literal["shot"] = "shot"
    source: str
    target: str
    from_: list[int] = Field(alias="from")
    to: list[int]
    damage: int


class DestroyedEvent(Record):
    id: int
    tick: int
    type: Literal["destroyed"] = "destroyed"
    target: str
    kind: str
    side: Side
    at: list[int]


class Battle(Record):
    events: list[ShotEvent | DestroyedEvent] = Field(default_factory=list)
    event_sequence: int = 0
    event_generation: int = 0
    economy: Economy | None = None
    weapons: dict[str, Weapon]
    pool: dict[str, str]
    orders: dict[str, Order] = {}
    next_id: int = 1
    passed: list[str] = []
    reserve_hp: dict[str,int] = {}
    ready: dict[str, int] = {}
    blocked: list[str] = []
    log: list[str] = []
    hill: str = "neutral"
    control_ticks: int = 0
    winner: str = ""
    scripted: bool = False
    hq_pool_fire: bool = False
    exhaustion_rule: bool = False
    overrides: dict[Side, Global] = {}


def distance(a, b):
    return hypot(a[0]-b[0], a[1]-b[1])


def position(o):
    return o.x, o.y


def clear(a, b, circles):
    """Test the entire segment, including both endpoints."""
    dx, dy = b[0]-a[0], b[1]-a[1]
    length = dx*dx + dy*dy
    for x, y, radius in circles:
        t = min(1, max(0, ((x-a[0])*dx + (y-a[1])*dy) / length)) if length else 0
        if (a[0]+t*dx-x)**2 + (a[1]+t*dy-y)**2 <= radius**2:
            return False
    return True


@lru_cache(maxsize=4096)
def waypoint(start, goal, circles):
    """A* on a 20-unit grid with visibility shortcuts to the exact goal."""
    if clear(start, goal, circles):
        return goal
    costs = {start: 0}
    queue = [(distance(start, goal), 0, start, start)]
    while queue:
        _, cost, here, first = heappop(queue)
        if costs[here] != cost:
            continue
        if clear(here, goal, circles):
            return first
        for dx in (-20, 0, 20):
            for dy in (-20, 0, 20):
                point = here[0]+dx, here[1]+dy
                if not (16 <= point[0] <= 584 and 16 <= point[1] <= 784):
                    continue
                new = cost + hypot(dx, dy)
                if new >= costs.get(point, float("inf")) or not clear(here, point, circles):
                    continue
                costs[point] = new
                heappush(queue, (new+distance(point, goal), new, point,
                                 point if here == start else first))
    return None


def blocks(side, other):
    return other.side != side or other.kind == "base"


def unit_radius(battle, kind):
    return battle.weapons[kind].radius if kind in battle.weapons else 16


def dispatch(state, side, kind, count, mission, route, source=None):
    dispatch_package(state, side, {kind: count}, mission, route, source)


def dispatch_package(state, side, package, mission, route="direct", source=None,
                     profile="defensive", points=None, escort=None, resource=None):
    from engine.world import Entity
    b = state.battle
    objects = state.scene.objects
    points = points or []
    if not package or any(k not in b.weapons or n < 1 for k,n in package.items()):
        raise ValueError("Ungültiges Paket")
    if len(points)>12 or (points and route!="direct"):
        raise ValueError("Bis zu zwölf Wegpunkte statt einer Flankenroute wählen")
    if mission=="patrol" and len({tuple(p) for p in points})<2:
        raise ValueError("Patrouille benötigt zwei verschiedene Wegpunkte")
    clearance = max(b.weapons[k].radius for k in package)
    for point in points:
        if len(point)!=2 or not (16<=point[0]<=584 and 16<=point[1]<=784):
            raise ValueError("Wegpunkt außerhalb des Spielfeldes")
        if any(t.kind in ("rock","river") and distance(position(t),point)<=t.radius+clearance for t in state.scene.terrain):
            raise ValueError("Wegpunkt am Fels blockiert")
        if any(distance(position(objects["hq_"+s]),point)<clearance+18 for s in ("blue","red")):
            raise ValueError("Wegpunkt im HQ")
    if source:
        old = b.orders.get(source)
        if not old or old.side != side:
            raise ValueError("Auftrag nicht verfügbar")
        available = {i:objects[i].kind for i in old.members}
    else:
        if b.overrides.get(side)=="stop":
            raise ValueError("Entsendung gestoppt")
        if mission == "recall":
            raise ValueError("Rückruf benötigt einen Auftrag")
        available = {i:k for i,k in b.pool.items() if i.startswith(side+"_")}
    members = []
    for kind, count in sorted(package.items()):
        ids = sorted(i for i,k in available.items() if k==kind)
        if len(ids)<count:
            raise ValueError("Nicht genügend Einheiten")
        members.extend(ids[:count])
    if mission == "collect":
        if (not b.economy or resource not in b.economy.sources
                or b.economy.sources[resource] == 0 or set(package) != {"collector"}):
            raise ValueError("Sammler und verfügbare Rohstoffquelle wählen")
    elif resource is not None:
        raise ValueError("Rohstoffquelle nur für Sammelaufträge")
    if mission == "escort":
        ally = objects.get(escort)
        if not ally or ally.side != side or ally.kind not in b.weapons:
            raise ValueError("Eigene mobile Einheit als Begleitziel wählen")
        if route != "direct" or points:
            raise ValueError("Eskorte folgt dem Ziel direkt")
        links = {i:o.escort for o in b.orders.values() if o.escort for i in o.members}
        node = escort
        seen = set(members)
        while node:
            if node in seen:
                raise ValueError("Zirkuläre Eskorte")
            seen.add(node)
            node = links.get(node)
    elif escort is not None:
        raise ValueError("Begleitziel nur für Eskorte")
    order = Order(side=side,mission=mission,route=route,members=members,profile=profile,points=points,escort=escort,resource=resource)
    if source:
        old.members = [i for i in old.members if i not in members]
        for i in members:
            old.progress.pop(i, None)
        if not old.members:
            del b.orders[source]
    else:
        hq = objects["hq_"+side]
        slots = []
        for dy in (-55, -5, 50):
            for dx in (0,-55,55,-110,110):
                slot = hq.x+dx, hq.y+dy*(1 if side == "blue" else -1)
                if any(t.kind in ("rock", "river") and distance(slot, position(t)) <= t.radius + clearance
                       for t in state.scene.terrain):
                    continue
                if all(distance(slot,position(o)) >= max(40, clearance + unit_radius(b,o.kind) + 2)
                       for o in objects.values() if blocks(side,o)):
                    slots.append(slot)
        # Prefer separate spawn positions for legibility. Friendly occupancy
        # never removes a slot, even if every exit is occupied by allies.
        allies = [position(o) for o in objects.values() if not blocks(side,o)]
        slots.sort(key=lambda slot: any(distance(slot,p)<40 for p in allies))
        if len(slots) < len(members):
            raise ValueError("HQ-Ausgang blockiert")
        for i, (x, y) in zip(members, slots):
            kind = b.pool.pop(i)
            objects[i] = Entity(kind=kind, side=side, x=x, y=y,
                                hp=b.reserve_hp.pop(i, state.scene.packs[state.scene.pack].types[kind].hp))
    b.passed = [i for i in b.passed if i not in members]
    b.orders[str(b.next_id)] = order
    b.next_id += 1


def target(objects, unit, weapon, rocks):
    choices = []
    for key, enemy in objects.items():
        if unit.side == enemy.side:
            continue
        d = distance(position(unit), position(enemy))
        damage = weapon.damage.get(enemy.kind, 0)
        if damage and weapon.minimum <= d <= weapon.reach:
            if weapon.indirect or clear(position(unit), position(enemy), rocks):
                choices.append((-damage, d, key))
    return min(choices)[2] if choices else None


def has_forces(battle, objects, side):
    if any(unit.side == side and unit.kind != "base" for unit in objects.values()):
        return True
    if any(key.startswith(side + "_") for key in battle.pool):
        return True
    economy = battle.economy
    if economy is None:
        return False
    if any(item.finishes is not None for item in economy.queue[side]):
        return True
    return any(recipe.cost <= economy.stock[side] for recipe in economy.recipes.values())


def advance(state, diagnostics=None):
    b = state.battle
    objects = state.scene.objects
    if b.scripted and state.tick == 1:
        for side in ("blue", "red"):
            dispatch(state, side, "rifle", 2, "hill", "direct")
            dispatch(state, side, "armor", 2, "attack", "direct")
    elif b.scripted and b.exhaustion_rule:
        # The test parties commit remaining reserves after losing their field army.
        for side in ("blue", "red"):
            if any(unit.side == side and unit.kind != "base" for unit in objects.values()):
                continue
            reserve = Counter(kind for key, kind in b.pool.items() if key.startswith(side + "_"))
            if reserve:
                try:
                    dispatch_package(state, side, reserve, "attack")
                except ValueError as error:
                    if str(error) != "HQ-Ausgang blockiert":
                        raise
    hill = next(t for t in state.scene.terrain if t.kind == "hill")
    rocks = tuple((t.x,t.y,t.radius) for t in state.scene.terrain if t.kind == "rock")
    terrain = tuple(t for t in state.scene.terrain if t.kind in ("rock","river"))
    # All escorts see their protected unit at the same movement boundary.
    starts = {i:position(o) for i,o in objects.items()}
    moving = set()
    retreating = set()
    b.blocked = []
    for order in list(b.orders.values()):
        for key in list(order.members):
            unit = objects[key]
            weapon = b.weapons[unit.kind]
            start = position(unit)
            other = "red" if unit.side == "blue" else "blue"
            override = b.overrides.get(unit.side)
            home = position(objects["hq_"+unit.side])
            enemy_hq = position(objects["hq_"+other])
            goal = {"attack":enemy_hq, "recall":home}.get(order.mission, position(hill))
            returning = order.mission=="recall"
            profile = order.profile
            if override in ("rally","retreat","defend"):
                goal = position(hill) if override=="rally" else home
                returning = False
                profile = "mission" if override=="retreat" else "defensive"
                if override=="retreat":
                    retreating.add(key)
            elif order.mission == "collect":
                economy = b.economy
                source = state.scene.terrain[order.resource]
                carried = economy.cargo.get(key, 0)
                remaining = economy.sources[order.resource]
                if carried >= 20 or not remaining:
                    goal = home
                    if distance(start, home) <= 48:
                        economy.stock[unit.side] += economy.cargo.pop(key, 0)
                        continue
                else:
                    goal = position(source)
                    if distance(start, goal) <= source.radius:
                        amount = min(2, 20 - carried, remaining)
                        economy.sources[order.resource] -= amount
                        economy.cargo[key] = carried + amount
                        continue
            elif order.escort:
                goal = starts[order.escort]
                # Catch up instead of pursuing unrelated targets away from the ally.
                profile = "mission" if distance(start,goal)>72 else "defensive"
            elif order.points:
                index = order.progress.get(key,0)
                if index<len(order.points) and distance(start,order.points[index])<=16:
                    index += 1
                    if order.mission=="patrol":
                        index %= len(order.points)
                    order.progress[key] = index
                if index<len(order.points):
                    goal = tuple(order.points[index])
            elif order.route != "direct" and key not in b.passed:
                via = (70 if order.route == "west" else 530, 400)
                if distance(start, via) > 24:
                    goal = via
                else:
                    b.passed.append(key)
            if returning and distance(start,goal)<=48 and goal==home:
                if b.economy:
                    b.economy.stock[unit.side] += b.economy.cargo.pop(key, 0)
                b.pool[key] = unit.kind
                b.reserve_hp[key] = unit.hp
                order.members.remove(key)
                del objects[key]
                continue
            enemy = target(objects,unit,weapon,rocks)
            if not returning and enemy:
                if profile in ("defensive","aggressive") or (goal==enemy_hq and enemy=="hq_"+other):
                    continue
            if profile=="aggressive" and not returning:
                nearby = [(distance(start,position(o)),i) for i,o in objects.items()
                          if o.side!=unit.side and o.kind!="base" and distance(start,position(o))<=weapon.reach+60]
                if nearby:
                    goal = position(objects[min(nearby)[1]])
            radius = 48 if goal==home else 42 if goal==position(hill) else 12
            if order.escort and goal==starts[order.escort] and override not in ("rally","retreat","defend"):
                radius = 48
            if distance(start,goal)<=radius:
                continue
            constraints = tuple((t.x,t.y,t.radius+weapon.radius) for t in terrain)
            if profile=="avoid" and not returning:
                threats = tuple((o.x,o.y,64) for o in objects.values()
                                if o.side!=unit.side and o.kind!="base" and
                                min(distance(start,position(o)),distance(goal,position(o)))>64)
                constraints += threats
            via = waypoint(start,goal,constraints)
            if diagnostics is not None:
                diagnostics[key] = {"next": via, "goal": goal, "reason": "Kein passierbarer Weg" if via is None else ""}
            if not via:
                b.blocked.append(key)
                continue
            dx, dy = via[0]-unit.x, via[1]-unit.y
            length = max(1, hypot(dx,dy))
            candidates = []
            for cosine,sine in ((1,0),(.71,.71),(.71,-.71),(0,1),(0,-1)):
                x = unit.x + round((dx*cosine-dy*sine)*weapon.speed/length)
                y = unit.y + round((dy*cosine+dx*sine)*weapon.speed/length)
                if not (16<=x<=584 and 16<=y<=784 and clear(start,(x,y),constraints)):
                    continue
                if any(blocks(unit.side,other) and distance((x,y),position(other)) < weapon.radius + unit_radius(b,other.kind) + 2
                       for other in objects.values()):
                    continue
                remaining = distance((x, y), via)
                if profile == "mission" and enemy and not returning and remaining >= distance(start, via):
                    continue
                candidates.append((remaining,x,y))
            if candidates:
                _,unit.x,unit.y = min(candidates)
                moving.add(key)
            else:
                b.blocked.append(key)
                if diagnostics is not None:
                    diagnostics[key]["reason"] = ("Weg blockiert · hält zum Feuern an"
                                                  if profile == "mission" and enemy and not returning
                                                  else "Kein freier Bewegungsschritt")

    b.events = [event for event in b.events if event.tick > state.tick - 20]
    damage = Counter()
    attackers = dict(objects)
    if b.hq_pool_fire:
        for key, kind in b.pool.items():
            side = key.split("_", 1)[0]
            hq = objects.get("hq_" + side)
            if hq and hq.hp > 0 and kind in b.weapons:
                attackers[key] = hq.model_copy(update={"kind": kind})
    for key, unit in sorted(attackers.items()):
        w = b.weapons.get(unit.kind)
        if not w:
            continue
        if b.ready.get(key,0)>state.tick:
            shot = "Waffe lädt nach"
        elif (key in moving or key in retreating) and not w.moving_fire:
            shot = "Waffe braucht Stillstand"
        else:
            shot = ""
        victim = None if shot else target(objects, unit, w, rocks)
        if diagnostics is not None:
            row = diagnostics.setdefault(key, {"next": None, "goal": None, "reason": ""})
            if victim:
                d = distance(position(unit), position(objects[victim]))
                base = w.damage[objects[victim].kind]
                row["shot"] = f"{victim} · {base} Matrixschaden · {d:.1f} Abstand · Gleichstand nach ID"
            else:
                row["shot"] = shot or "Kein Ziel mit positivem Matrixschaden, passender Reichweite und freier Schusslinie"
        if victim:
            state.rng = (1664525*state.rng+1013904223)%2**32
            amount = w.damage[objects[victim].kind] if state.rng%100 < w.accuracy else 0
            if amount and w.spread:
                state.rng = (1664525*state.rng+1013904223)%2**32
                percent = 100 + state.rng % (2*w.spread+1) - w.spread
                amount = (amount*percent+50)//100
            damage[victim] += amount
            b.ready[key] = state.tick+w.cooldown
            b.event_sequence += 1
            b.events.append(ShotEvent.model_validate({
                "id": b.event_sequence, "tick": state.tick, "source": key, "target": victim,
                "from": list(position(unit)), "to": list(position(objects[victim])), "damage": amount,
            }))
            b.log.append(f"{state.tick} · {key} → {victim} · −{amount}")
    for key, amount in damage.items():
        obj = objects[key]
        obj.hp = max(0,obj.hp-amount)
        if not obj.hp and obj.kind != "base":
            b.event_sequence += 1
            b.events.append(DestroyedEvent(
                id=b.event_sequence, tick=state.tick, target=key,
                kind=obj.kind, side=obj.side, at=list(position(obj)),
            ))
            del objects[key]
            if b.economy:
                b.economy.cargo.pop(key, None)
    for oid, order in list(b.orders.items()):
        order.members = [i for i in order.members if i in objects]
        if not order.members:
            del b.orders[oid]
        elif order.escort and order.escort not in objects:
            b.log.append(f"{state.tick} · #{oid} · {order.escort} nicht mehr im Feld · Rückruf")
            order.escort = None
            order.mission = "recall"
    b.log = b.log[-24:]
    sides = {o.side for o in objects.values() if o.kind != "collector" and o.kind in b.weapons and distance(position(o),position(hill))<=hill.radius}
    status = next(iter(sides)) if len(sides)==1 else "umkämpft" if sides else "neutral"
    b.control_ticks = (b.control_ticks+1 if status==b.hill else 1) if len(sides)==1 else 0
    b.hill = status
    alive = [
        side for side in ("blue", "red")
        if objects["hq_" + side].hp and (
            not b.exhaustion_rule or has_forces(b, objects, side)
        )
    ]
    if len(alive)<2:
        b.winner = alive[0] if alive else "unentschieden"
        state.status = "ended"
    elif b.economy:
        b.economy.advance(b, state.tick)

"""Pure, deterministic P0 simulation. Coordinates are integer map units."""
from hashlib import sha256
import json
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Key = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_-]{0,31}$")]
Name = Annotated[str, Field(min_length=1, max_length=50)]


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)


class Kind(Model):
    name: Name
    symbol: Literal["hq", "infantry", "tank", "tower", "supply"]
    hp: int = Field(ge=1, le=100000)
    building: bool = False


class Pack(Model):
    name: Name
    factions: dict[Key, Name]
    types: dict[Key, Kind]


class Point(Model):
    x: int = Field(ge=0, le=600)
    y: int = Field(ge=0, le=800)


class Entity(Point):
    side: Literal["blue", "red"]
    kind: Key
    hp: int = Field(gt=0)


class Terrain(Point):
    kind: Literal["rock", "source", "hill"]
    radius: int = Field(gt=0, le=100)


class Scenario(Model):
    packs: dict[Key, Pack]
    pack: Key
    faction: Key
    terrain: list[Terrain]
    objects: dict[Key, Entity]

    @model_validator(mode="after")
    def references(self):
        pack = self.packs.get(self.pack)
        if not pack or self.faction not in pack.factions:
            raise ValueError("Paket oder Fraktion fehlt")
        hqs = []
        for obj in self.objects.values():
            kind = pack.types.get(obj.kind)
            if not kind or obj.hp > kind.hp:
                raise ValueError("Typ fehlt oder HP überschritten")
            if kind.symbol == "hq":
                hqs.append(obj.side)
                if not kind.building:
                    raise ValueError("HQ muss Gebäude sein")
            for area in self.terrain:
                if area.kind == "rock" and (obj.x-area.x)**2 + (obj.y-area.y)**2 <= area.radius**2:
                    raise ValueError("Position im Fels")
        if sorted(hqs) != ["blue", "red"] or sum(t.kind == "hill" for t in self.terrain) != 1:
            raise ValueError("Je Seite ein HQ und genau ein Hill erforderlich")
        return self


class State(Model):
    initial: Scenario
    scene: Scenario
    seed: int = Field(ge=0, le=4294967295)
    rng: int
    tick: int = 0
    revision: int = 1
    speed: Literal[1, 2, 4] = 1
    status: Literal["paused", "running", "ended"] = "paused"

    @classmethod
    def create(cls, scene, seed):
        return cls(initial=scene, scene=scene.model_copy(deep=True), seed=seed, rng=seed)

    def advance(self, count):
        for _ in range(count):
            self.tick += 1
            # Scripted patrols exercise the clock and RNG before pathfinding in P1.
            if self.tick % 10 == 0:
                for key, obj in sorted(self.scene.objects.items()):
                    if key not in ("scout_blue", "scout_red"):
                        continue
                    if self.scene.packs[self.scene.pack].types[obj.kind].building:
                        continue
                    self.rng = (1664525 * self.rng + 1013904223) % 2**32
                    x = obj.x + (6 if self.rng >> 31 else -6)
                    if 15 <= x <= 585 and all(
                        t.kind != "rock" or (x-t.x)**2 + (obj.y-t.y)**2 > t.radius**2
                        for t in self.scene.terrain
                    ):
                        obj.x = x

    def digest(self):
        return sha256(json.dumps(self.model_dump(), sort_keys=True).encode()).hexdigest()

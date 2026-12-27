"""Finite resource sources and one production slot per HQ."""
from pydantic import BaseModel, Field


class Recipe(BaseModel):
    cost: int = Field(gt=0)
    ticks: int = Field(gt=0)


class Production(BaseModel):
    kind: str
    finishes: int | None = None


class Economy(BaseModel):
    stock: dict[str, int]
    sources: dict[int, int]
    recipes: dict[str, Recipe]
    queue: dict[str, list[Production]]
    cargo: dict[str, int] = {}
    next_unit: int = 1

    def enqueue(self, side, kind, count):
        if kind not in self.recipes or not 1 <= count <= 12:
            raise ValueError("Einheitentyp oder Menge ungültig")
        queue = self.queue[side]
        if len(queue) + count > 24:
            raise ValueError("Produktionswarteschlange voll")
        queue.extend(Production(kind=kind) for _ in range(count))

    def advance(self, battle, tick):
        for side, queue in self.queue.items():
            if queue and queue[0].finishes is not None:
                if queue[0].finishes > tick:
                    continue
                finished = queue.pop(0)
                battle.pool[f"{side}_p{self.next_unit}"] = finished.kind
                self.next_unit += 1
            for index, item in enumerate(queue):
                recipe = self.recipes[item.kind]
                if self.stock[side] >= recipe.cost:
                    queue.insert(0, queue.pop(index))
                    self.stock[side] -= recipe.cost
                    item.finishes = tick + recipe.ticks
                    break

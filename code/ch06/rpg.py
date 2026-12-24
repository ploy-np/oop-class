# Six relationships of a UML class diagram, in one small role-playing game.
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional, Protocol


class Character(ABC):
    def __init__(self, name: str):
        self.name = name
        self._hp = 10

    @abstractmethod
    def attack(self) -> int: ...


class Monster(Character):                            # inheritance
    def attack(self) -> int:
        return 2


class Item:
    def __init__(self, name: str, weight: float):
        self.name, self.weight = name, weight


class Inventory:
    def __init__(self):
        self._items: list[Item] = []                 # aggregation: items exist before they are added

    def add(self, item: Item) -> None:
        self._items.append(item)

    def weight(self) -> float:
        return sum(item.weight for item in self._items)


class ScoreStore(Protocol):
    def save(self, name: str, score: int) -> None: ...


class MemoryStore:                                   # realization: matches ScoreStore
    def __init__(self):
        self.rows: list[tuple[str, int]] = []

    def save(self, name: str, score: int) -> None:
        self.rows.append((name, score))


class Player(Character):                             # inheritance
    def __init__(self, name: str):
        super().__init__(name)
        self.inventory = Inventory()                 # composition: made here, dies with the player
        self.target: Optional[Monster] = None        # association: knows 0 or 1 monster
        self.score = 0

    def attack(self) -> int:
        return 3

    def save(self, store: ScoreStore) -> None:       # dependency: used, not kept
        store.save(self.name, self.score)


class Guild:
    def __init__(self, name: str, members: list[Player]):
        self.name = name
        self.members = members                       # aggregation: players exist without the guild


ann, ben = Player("Ann"), Player("Ben")
ann.inventory.add(Item("sword", 3.5))
ann.target = Monster("troll")
owls = Guild("Owls", [ann, ben])
store = MemoryStore()
ann.save(store)
print(owls.name, [p.name for p in owls.members], ann.inventory.weight(), ann.target.name, store.rows)

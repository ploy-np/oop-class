# Structural typing with Protocol: anything that has area() is accepted, no inheritance needed.
from typing import Protocol


class HasArea(Protocol):
    def area(self) -> float: ...


def total_area(items: list[HasArea]) -> float:
    return sum(item.area() for item in items)


class Tile:                    # never heard of HasArea
    def __init__(self, n: int):
        self.n = n

    def area(self) -> float:
        return 0.25 * self.n


print(total_area([Tile(4), Tile(8)]))
print(total_area([Tile(4), "floor"]))    # a type checker flags this

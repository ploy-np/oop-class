# __slots__: a fixed set of attributes, no per-object __dict__, less memory, typos caught.
import tracemalloc


class Point:
    def __init__(self, x, y):
        self.x, self.y = x, y


class SlotPoint:
    __slots__ = ("x", "y")

    def __init__(self, x, y):
        self.x, self.y = x, y


p = SlotPoint(1, 2)
try:
    p.colour = "red"
except AttributeError as e:
    print("AttributeError:", e)

for cls in (Point, SlotPoint):
    tracemalloc.start()
    points = [cls(i, i) for i in range(100_000)]
    size, _ = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"{cls.__name__:<9} {size / 1e6:4.1f} MB for 100,000 points")

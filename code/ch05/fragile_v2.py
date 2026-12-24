# The fragile base class, part 2: we "fixed" our subclass, then the library changed its inside.
class Inventory:                 # the library's v2
    def __init__(self):
        self._items = []

    def add(self, item):
        self._items.append(item)

    def add_many(self, items):
        self._items.extend(items)  # faster; no add


class CountingInventory(Inventory):   # only add
    def __init__(self):
        super().__init__()
        self.added = 0

    def add(self, item):
        self.added += 1
        super().add(item)


bag = CountingInventory()
bag.add_many(["sword", "shield"])
print("added:", bag.added)               # we expect 2

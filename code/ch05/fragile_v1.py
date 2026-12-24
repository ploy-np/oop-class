# The fragile base class, part 1: our subclass counts items, and counts some of them twice.
class Inventory:                 # a library's class, v1
    def __init__(self):
        self._items = []

    def add(self, item):
        self._items.append(item)

    def add_many(self, items):
        for item in items:
            self.add(item)               # v1: add_many calls add


class CountingInventory(Inventory):   # ours
    def __init__(self):
        super().__init__()
        self.added = 0

    def add(self, item):
        self.added += 1
        super().add(item)

    def add_many(self, items):
        self.added += len(items)
        super().add_many(items)


bag = CountingInventory()
bag.add_many(["sword", "shield"])
print("added:", bag.added)               # we expect 2

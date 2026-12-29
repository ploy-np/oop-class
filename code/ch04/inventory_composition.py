# Composition: CountingInventory HAS an Inventory and uses only its public methods.
class Inventory:                 # library v2 (v1 works too)
    def __init__(self):
        self._items = []

    def add(self, item):
        self._items.append(item)

    def add_many(self, items):
        self._items.extend(items)


class CountingInventory:
    def __init__(self, inventory: Inventory):
        self._inventory = inventory      # has-a, not is-a
        self.added = 0

    def add(self, item):
        self.added += 1
        self._inventory.add(item)        # delegate

    def add_many(self, items):
        self.added += len(items)
        self._inventory.add_many(items)  # count once


bag = CountingInventory(Inventory())
bag.add_many(["sword", "shield"])
bag.add("potion")
print("added:", bag.added)               # we expect 3

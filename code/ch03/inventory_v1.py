# Inventory, version 1: a list of (name, quantity) tuples.
class Inventory:
    def __init__(self):
        self._items = []

    def add(self, name, qty):
        for i, (item, have) in enumerate(self._items):
            if item == name:
                self._items[i] = (name, have + qty)
                return
        self._items.append((name, qty))

    def quantity(self, name):
        for item, have in self._items:
            if item == name:
                return have
        return 0

    def names(self):
        return sorted(item for item, _ in self._items)

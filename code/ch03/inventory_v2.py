# Inventory, version 2: a dict name -> quantity (faster lookups, same interface).
class Inventory:
    def __init__(self):
        self._items = {}

    def add(self, name, qty):
        self._items[name] = self._items.get(name, 0) + qty

    def quantity(self, name):
        return self._items.get(name, 0)

    def names(self):
        return sorted(self._items)

# Inventory, version 3: an SQLite table (shared, saved to disk; same interface).
import sqlite3


class Inventory:
    def __init__(self, path=":memory:"):
        self._db = sqlite3.connect(path)
        self._db.execute(
            "CREATE TABLE IF NOT EXISTS items"
            " (name TEXT PRIMARY KEY, qty INT)")

    def add(self, name, qty):
        self._db.execute(
            "INSERT INTO items VALUES (?, ?)"
            " ON CONFLICT(name) DO UPDATE"
            " SET qty = qty + excluded.qty",
            (name, qty))

    def quantity(self, name):
        row = self._db.execute(
            "SELECT qty FROM items WHERE name = ?",
            (name,)).fetchone()
        return row[0] if row else 0

    def names(self):
        rows = self._db.execute(
            "SELECT name FROM items ORDER BY name")
        return [name for (name,) in rows]

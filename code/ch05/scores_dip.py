# Dependency inversion: Game depends on "something that stores scores", not on a file.
import json
from pathlib import Path
from typing import Protocol


class ScoreStore(Protocol):
    def save(self, name: str, score: int) -> None: ...
    def top(self, n: int) -> list[tuple[str, int]]: ...


class Game:
    def __init__(self, store: ScoreStore):   # injected
        self.store = store

    def game_over(self, player: str, score: int) -> list[tuple[str, int]]:
        self.store.save(player, score)
        return self.store.top(3)


class MemoryStore:                           # for tests
    def __init__(self):
        self._scores: list[tuple[str, int]] = []

    def save(self, name, score):
        self._scores.append((name, score))

    def top(self, n):
        return sorted(self._scores, key=lambda p: p[1], reverse=True)[:n]


class JsonFileStore(MemoryStore):            # for the real game: kept on disk
    def __init__(self, path: str):
        super().__init__()
        self.path = Path(path)
        if self.path.exists():
            self._scores = [tuple(p) for p in json.loads(self.path.read_text())]

    def save(self, name, score):
        super().save(name, score)
        self.path.write_text(json.dumps(self._scores))


if __name__ == "__main__":
    game = Game(MemoryStore())               # or JsonFileStore("scores.json")
    for player, score in [("Ann", 120), ("Ben", 340), ("Chai", 90), ("Dao", 200)]:
        best = game.game_over(player, score)
    print(best)

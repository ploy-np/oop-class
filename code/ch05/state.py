# State: each scene is an object; handle() returns the scene that comes next.
from abc import ABC, abstractmethod


class Scene(ABC):
    @abstractmethod
    def handle(self, key: str) -> "Scene": ...

    @abstractmethod
    def draw(self) -> str: ...


class Menu(Scene):
    def handle(self, key):
        return Playing() if key == "enter" else self

    def draw(self):
        return "MENU  press enter"


class Playing(Scene):
    def __init__(self):
        self.score = 0                                 # state that only this scene needs

    def handle(self, key):
        if key == "space":
            self.score += 10
        elif key == "p":
            return Paused(self)                        # remember where to come back to
        elif key == "x":
            return GameOver(self.score)
        return self

    def draw(self):
        return f"PLAYING  score {self.score}"


class Paused(Scene):                                   # ignores every key but p
    def __init__(self, game: Playing):
        self.game = game

    def handle(self, key):
        return self.game if key == "p" else self

    def draw(self):
        return "PAUSED"


class GameOver(Scene):
    def __init__(self, score):
        self.score = score

    def handle(self, key):
        return Menu() if key == "enter" else self

    def draw(self):
        return f"GAME OVER  score {self.score}"


class Game:
    def __init__(self):
        self.scene: Scene = Menu()

    def press(self, key):                              # the only switch
        self.scene = self.scene.handle(key)


game = Game()
for key in ["enter", "space", "p", "space", "p", "space", "x", "enter"]:
    game.press(key)
    print(f"{key:<6} {game.scene.draw()}")

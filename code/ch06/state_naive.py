# Game scenes, naive: a mode string, and the same if-chain in every method.
class Game:
    def __init__(self):
        self.mode = "menu"
        self.score = 0

    def handle_key(self, key):
        if self.mode == "menu":
            if key == "enter":
                self.mode = "playing"
        elif self.mode == "playing":
            if key == "space":
                self.score += 10
            elif key == "p":
                self.mode = "paused"
            elif key == "x":
                self.mode = "over"
        elif self.mode == "paused":
            if key == "p":
                self.mode = "playing"
        elif self.mode == "over":
            if key == "enter":
                self.mode, self.score = "menu", 0

    def draw(self):
        if self.mode == "menu":
            return "MENU  press enter"
        elif self.mode == "playing":
            return f"PLAYING  score {self.score}"
        elif self.mode == "paused":
            return "PAUSED"
        elif self.mode == "over":
            return f"GAME OVER  score {self.score}"


game = Game()
for key in ["enter", "space", "p", "space", "p", "space", "x", "enter"]:
    game.handle_key(key)
    print(f"{key:<6} {game.draw()}")

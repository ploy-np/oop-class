# A God class: one Game that does everything. (A shortened stand-in for a 600-line student game.)
# It runs as a text game in a corridor of 10 cells, so it needs no pygame.
import json
import os


class Game:
    def __init__(self):
        self.mode = "menu"                    # "menu" | "playing" | "paused" | "over"
        self.player_x = 0
        self.lives = 3
        self.score = 0
        self.high_score = 0
        self.enemies = [{"name": "goblin", "x": 4, "ai": "chase", "hp": 1},
                        {"name": "orc", "x": 5, "ai": "patrol", "hp": 1,
                         "left": 3, "right": 7, "step": 1},
                        {"name": "slime", "x": 8, "ai": "flee", "hp": 1}]
        self.messages = []
        self.achievements = set()
        self.sound_on = True
        self.save_path = "save.json"

    # ---------------- input: every key means something different in every mode
    def handle_key(self, key):
        if self.mode == "menu":
            if key == "enter":
                self.mode = "playing"
        elif self.mode == "playing":
            if key == "left":
                self.player_x = max(0, self.player_x - 1)
            elif key == "right":
                self.player_x = min(9, self.player_x + 1)
            elif key == "space":
                self.attack()
            elif key == "p":
                self.mode = "paused"
        elif self.mode == "paused":
            if key == "p":
                self.mode = "playing"
        elif self.mode == "over":
            if key == "enter":
                self.__init__()

    # ---------------- enemy AI: one branch per kind of brain
    def move_enemies(self):
        if self.mode != "playing":
            return
        for e in self.enemies:
            if e["ai"] == "chase":
                e["x"] += 1 if self.player_x > e["x"] else -1 if self.player_x < e["x"] else 0
            elif e["ai"] == "patrol":
                if not e["left"] <= e["x"] + e["step"] <= e["right"]:
                    e["step"] = -e["step"]
                e["x"] += e["step"]
            elif e["ai"] == "flee":
                e["x"] += -1 if self.player_x > e["x"] else 1
                e["x"] = min(9, max(0, e["x"]))
            if e["x"] == self.player_x:
                self.lose_life()

    # ---------------- scoring: knows the HUD, the sound, the achievements and the save file
    def attack(self):
        for e in self.enemies:
            if abs(e["x"] - self.player_x) <= 1:
                e["hp"] -= 1
                if e["hp"] == 0:
                    self.score += 10
                    self.messages.append(f"+10  score {self.score}")
                    if self.sound_on:
                        self.messages.append("♪ ding")
                    if self.score >= 20 and "hunter" not in self.achievements:
                        self.achievements.add("hunter")
                        self.messages.append("★ achievement: hunter")
                    if self.score > self.high_score:
                        self.high_score = self.score
                        with open(self.save_path, "w") as f:
                            json.dump({"high": self.high_score}, f)
        self.enemies = [e for e in self.enemies if e["hp"] > 0]

    def lose_life(self):
        self.lives -= 1
        if self.sound_on:
            self.messages.append("♪ ouch")
        if self.lives == 0:
            self.mode = "over"

    # ---------------- drawing: the same mode chain again
    def draw(self):
        if self.mode == "menu":
            return "== CORRIDOR ==  press enter"
        elif self.mode == "paused":
            return "-- paused --"
        elif self.mode == "over":
            return f"GAME OVER  score {self.score}  best {self.high_score}"
        row = ["."] * 10
        for e in self.enemies:
            row[e["x"]] = e["name"][0].upper()
        row[self.player_x] = "@"
        return "".join(row) + f"  lives {self.lives}  score {self.score}"


if __name__ == "__main__":
    game = Game()
    game.save_path = os.devnull               # don't leave a file behind in this demo
    for key in ["enter", "wait", "wait", "space", "right", "right", "space", "p", "right", "p"]:
        game.handle_key(key)
        game.move_enemies()
        print(f"{key:<6}", game.draw(), *game.messages)
        game.messages.clear()

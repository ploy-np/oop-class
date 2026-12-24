# Command: each action is an object that can do and undo itself.
class Move:
    def __init__(self, piece, dx):
        self.piece, self.dx = piece, dx

    def do(self):
        self.piece["x"] += self.dx

    def undo(self):
        self.piece["x"] -= self.dx


class Editor:
    def __init__(self):
        self._done = []

    def run(self, command):
        command.do()
        self._done.append(command)

    def undo(self):
        if self._done:
            self._done.pop().undo()


hero = {"x": 0}
editor = Editor()
for dx in (3, 2, -1):
    editor.run(Move(hero, dx))
print("after 3 moves:", hero["x"])
editor.undo()
editor.undo()
print("after 2 undos:", hero["x"])

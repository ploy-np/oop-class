# Enemy AI, naive: one Enemy class, one branch per kind of brain.
class Enemy:
    def __init__(self, name, x, ai, left=0, right=9):
        self.name, self.x, self.ai = name, x, ai
        self.left, self.right, self.step = left, right, 1     # only patrollers use these

    def take_turn(self, player_x):
        if self.ai == "chase":
            self.x += 1 if player_x > self.x else -1 if player_x < self.x else 0
        elif self.ai == "patrol":
            if not self.left <= self.x + self.step <= self.right:
                self.step = -self.step
            self.x += self.step
        elif self.ai == "flee":
            self.x += -1 if player_x > self.x else 1


orc = Enemy("orc", 5, "patrol", left=3, right=7)
for turn in range(6):
    orc.take_turn(player_x=0)
    print(orc.x, end=" ")
print()

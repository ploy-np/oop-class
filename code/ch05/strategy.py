# Strategy: the enemy HAS a brain object; every brain has next_x(me, player).
from typing import Protocol


class Brain(Protocol):
    def next_x(self, me: int, player: int) -> int: ...


class Chase:                                            # one step towards the player
    def next_x(self, me, player):
        if player > me:
            return me + 1
        if player < me:
            return me - 1
        return me


class Flee:
    def next_x(self, me, player):
        return me - 1 if player > me else me + 1


class Patrol:
    def __init__(self, lo, hi):
        self.lo, self.hi = lo, hi
        self.step = 1                                   # its own state

    def next_x(self, me, player):
        if not self.lo <= me + self.step <= self.hi:
            self.step = -self.step
        return me + self.step


class Enemy:
    def __init__(self, name, x, brain: Brain):
        self.name, self.x, self.brain = name, x, brain
        self.hp = 3

    def take_turn(self, player_x):
        self.x = self.brain.next_x(self.x, player_x)    # never changes

    def hit(self):
        self.hp -= 1
        if self.hp == 1:
            self.brain = Flee()                          # swap the strategy at run time


goblin = Enemy("goblin", 6, Chase())
for turn in range(5):
    if turn == 2:
        goblin.hit()
        goblin.hit()
    goblin.take_turn(player_x=2)
    brain = type(goblin.brain).__name__
    print(f"turn {turn}: x={goblin.x} hp={goblin.hp}", brain)

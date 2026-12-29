# A strategy can be a plain function when it needs no state of its own.
words = ["kiwi", "fig", "banana", "apple"]
print(sorted(words))                                # default: alphabetical
print(sorted(words, key=len))                       # strategy: by length
print(sorted(words, key=lambda w: w[-1]))           # strategy: by last letter


def chase(me, player):
    return me + 1 if player > me else me - 1 if player < me else me


def stand_still(me, player):
    return me


class Enemy:
    def __init__(self, x, brain):
        self.x, self.brain = x, brain       # any function (me, player) -> x

    def take_turn(self, player_x):
        self.x = self.brain(self.x, player_x)


e = Enemy(5, chase)
e.take_turn(0)
e.brain = stand_still
e.take_turn(0)
print(e.x)

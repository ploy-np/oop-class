# Observer: Score publishes "score" events; anyone can subscribe without Score knowing them.
from collections import defaultdict


class EventBus:
    def __init__(self):
        self._subs = defaultdict(list)       # event -> callbacks

    def subscribe(self, event, callback):
        self._subs[event].append(callback)

    def unsubscribe(self, event, callback):
        self._subs[event].remove(callback)

    def publish(self, event, **data):
        for callback in list(self._subs[event]):
            callback(**data)


class Score:                                           # knows the bus, not the listeners
    def __init__(self, bus):
        self.points = 0
        self._bus = bus

    def add(self, n):
        self.points += n
        self._bus.publish("score", gained=n,
                          points=self.points)


class Hud:
    def on_score(self, points, gained):
        print(f"  HUD    score {points}")


class Achievements:
    def __init__(self):
        self.unlocked = False

    def on_score(self, points, gained):
        if points >= 20 and not self.unlocked:
            self.unlocked = True
            print("  Achv   ★ hunter")


def ding(points, gained):                              # a plain function works too
    print("  Sound  ♪ ding")


bus = EventBus()
score = Score(bus)
hud, achievements = Hud(), Achievements()
bus.subscribe("score", hud.on_score)
bus.subscribe("score", ding)
bus.subscribe("score", achievements.on_score)

print("add(10)")
score.add(10)
bus.unsubscribe("score", ding)                         # the player turns the sound off
print("add(10)")
score.add(10)

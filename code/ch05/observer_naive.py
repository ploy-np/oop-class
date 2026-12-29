# Scoring, naive: Score calls everybody who cares, by name.
class Hud:
    def show(self, points):
        print(f"  HUD    score {points}")


class Sound:
    def play(self, name):
        print(f"  Sound  ♪ {name}")


class Achievements:
    def __init__(self):
        self.unlocked = False

    def check(self, points):
        if points >= 20 and not self.unlocked:
            self.unlocked = True
            print("  Achv   ★ hunter")


class Score:
    def __init__(self, hud, sound, achievements):     # grows with every new feature
        self.points = 0
        self.hud, self.sound, self.achievements = hud, sound, achievements

    def add(self, n):
        self.points += n
        self.hud.show(self.points)                    # Score must know every listener,
        self.sound.play("ding")                       # what each method is called,
        self.achievements.check(self.points)          # and in what order to call them


score = Score(Hud(), Sound(), Achievements())
for n in (10, 10):
    print(f"add({n})")
    score.add(n)

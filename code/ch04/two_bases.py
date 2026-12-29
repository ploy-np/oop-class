# A class may have two base classes. Python searches them from left to right.
class Walker:
    def move(self):
        return "walks"


class Swimmer:
    def move(self):
        return "swims"

    def dive(self):
        return "dives"


class Duck(Walker, Swimmer):
    pass


d = Duck()
print(d.move(), "and", d.dive())
print([c.__name__ for c in Duck.__mro__])
print(isinstance(d, Walker), isinstance(d, Swimmer))

# Polymorphism: the same call, thing.speak(), runs a different method for each object.
class Dog:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return f"{self.name} says woof"


class Cat:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return f"{self.name} says meow"


class Robot:                       # not a pet, no shared base class...
    def speak(self):
        return "beep boop"         # ...but it can speak, so the loop accepts it


for thing in [Dog("Rex"), Cat("Tom"), Robot()]:
    print(thing.speak())           # one call, three behaviours

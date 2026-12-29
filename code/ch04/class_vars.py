# Class variables are shared by every instance; instance variables belong to one object.
class Counter:
    created = 0                          # class variable: one, shared

    def __init__(self):
        Counter.created += 1             # update it through the class
        self.clicks = 0                  # instance variable: one per object


a, b = Counter(), Counter()
a.clicks += 1
print(Counter.created, a.clicks, b.clicks)

a.created = 99                           # careful: this makes a NEW instance variable on a
print(Counter.created, a.created, b.created)


class Team:
    members = []                         # bug: one list shared by every team

    def join(self, name):
        self.members.append(name)


red, blue = Team(), Team()
red.join("Ann")
print(blue.members)

# Composition over inheritance: an Enemy HAS a way to move and a way to attack.
class Walk:
    def move(self, x): return x + 1

class Fly:
    def move(self, x): return x + 3

class Bite:
    def attack(self): return "bites"

class Shoot:
    def attack(self): return "shoots"


class Enemy:
    def __init__(self, name, mover, weapon):
        self.name, self.x = name, 0
        self.mover, self.weapon = mover, weapon      # its parts

    def turn(self):
        self.x = self.mover.move(self.x)
        return f"{self.name:<5} x={self.x}  {self.weapon.attack()}"


bat, drone = Enemy("bat", Fly(), Bite()), Enemy("drone", Fly(), Shoot())
print(bat.turn())
print(drone.turn())
bat.mover = Walk()                       # swap a part at run time
print(bat.turn())

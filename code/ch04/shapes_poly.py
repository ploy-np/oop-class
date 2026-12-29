# Version B: each kind of shape is a class that knows its own area, perimeter and label.
import math


class Circle:
    def __init__(self, r):
        self.r = r

    def area(self):
        return math.pi * self.r ** 2

    def perimeter(self):
        return 2 * math.pi * self.r

    def label(self):
        return f"circle r={self.r}"


class Rectangle:
    def __init__(self, w, h):
        self.w, self.h = w, h

    def area(self):
        return self.w * self.h

    def perimeter(self):
        return 2 * (self.w + self.h)

    def label(self):
        return f"rect {self.w}x{self.h}"


class Square:
    def __init__(self, side):
        self.side = side

    def area(self):
        return self.side ** 2

    def perimeter(self):
        return 4 * self.side

    def label(self):
        return f"square {self.side}"


class Triangle:                 # new class, no edits above
    def __init__(self, a, b, c):
        self.a, self.b, self.c = a, b, c

    def area(self):
        p = (self.a + self.b + self.c) / 2
        return math.sqrt(p * (p - self.a) * (p - self.b) * (p - self.c))

    def perimeter(self):
        return self.a + self.b + self.c

    def label(self):
        return f"tri {self.a}-{self.b}-{self.c}"


shapes = [Circle(1), Rectangle(3, 2), Square(2), Triangle(3, 4, 5)]
for s in shapes:
    print(f"{s.label():<14} area {s.area():6.2f}  perimeter {s.perimeter():6.2f}")

# An abstract base class: shared code lives in Shape, and every subclass must supply three methods.
import math
from abc import ABC, abstractmethod


class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...

    @abstractmethod
    def perimeter(self) -> float: ...

    @abstractmethod
    def label(self) -> str: ...

    def describe(self) -> str:                  # concrete: shared by all shapes
        return (f"{self.label():<14} area {self.area():6.2f}"
                f"  perimeter {self.perimeter():6.2f}")


class Circle(Shape):
    def __init__(self, r: float):
        self.r = r

    def area(self) -> float:
        return math.pi * self.r ** 2

    def perimeter(self) -> float:
        return 2 * math.pi * self.r

    def label(self) -> str:
        return f"circle r={self.r}"


class Rectangle(Shape):
    def __init__(self, w: float, h: float):
        self.w, self.h = w, h

    def area(self) -> float:
        return self.w * self.h

    def perimeter(self) -> float:
        return 2 * (self.w + self.h)

    def label(self) -> str:
        return f"rect {self.w}x{self.h}"


class Square(Rectangle):          # is-a rectangle
    def __init__(self, side: float):
        super().__init__(side, side)

    def label(self) -> str:       # area, perimeter: inherited
        return f"square {self.w}"


class Triangle(Shape):
    def __init__(self, a: float, b: float, c: float):
        self.a, self.b, self.c = a, b, c

    def area(self) -> float:
        p = (self.a + self.b + self.c) / 2
        return math.sqrt(p * (p - self.a) * (p - self.b) * (p - self.c))

    def perimeter(self) -> float:
        return self.a + self.b + self.c

    def label(self) -> str:
        return f"tri {self.a}-{self.b}-{self.c}"


if __name__ == "__main__":
    for shape in [Circle(1), Rectangle(3, 2), Square(2), Triangle(3, 4, 5)]:
        print(shape.describe())
    print([cls.__name__ for cls in Square.__mro__])
    print(isinstance(Square(2), Rectangle), issubclass(Square, Shape))
    try:
        Shape()
    except TypeError as e:
        print("TypeError:", e)

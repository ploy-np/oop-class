# A Pythonic API: a 2-D vector that works with + - * == abs() len() and unpacking.
import math


class Vector:
    def __init__(self, x=0.0, y=0.0):
        self.x, self.y = x, y

    def __repr__(self):                       # repr(v), the REPL
        return f"Vector({self.x!r}, {self.y!r})"

    def __eq__(self, other):                  # v == w
        if not isinstance(other, Vector):
            return NotImplemented
        return (self.x, self.y) == (other.x, other.y)

    def __add__(self, other):                 # v + w
        if not isinstance(other, Vector):
            return NotImplemented
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other):                 # v - w
        if not isinstance(other, Vector):
            return NotImplemented
        return Vector(self.x - other.x, self.y - other.y)

    def __mul__(self, k):                     # v * 3
        if not isinstance(k, (int, float)):
            return NotImplemented
        return Vector(self.x * k, self.y * k)

    __rmul__ = __mul__                        # 3 * v

    def __abs__(self):                        # abs(v): the length
        return math.hypot(self.x, self.y)

    def __len__(self):                        # len(v): 2 numbers
        return 2

    def __iter__(self):                       # for c in v; x, y = v
        yield self.x
        yield self.y


if __name__ == "__main__":
    pos, vel = Vector(3, 4), Vector(1, -2)
    print(pos + vel * 2)
    print(abs(pos), len(pos), pos == Vector(3, 4))
    x, y = pos
    print(x, y, list(2 * vel))
    print([Vector(), pos])
    try:
        pos + 5
    except TypeError as e:
        print("TypeError:", e)

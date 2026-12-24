# A Fraction you can add, compare, sort, hash and print: Python calls the magic methods.
from functools import total_ordering
from math import gcd


@total_ordering                      # writes <= > >= from == and <
class Fraction:
    def __init__(self, num, den=1):
        if den == 0:
            raise ZeroDivisionError("denominator is 0")
        if den < 0:
            num, den = -num, -den
        g = gcd(num, den)
        self._num, self._den = num // g, den // g    # lowest terms

    @staticmethod
    def _of(x):                      # an int is a fraction too
        if isinstance(x, Fraction):
            return x
        if isinstance(x, int):
            return Fraction(x)
        return None

    def __repr__(self):
        return f"Fraction({self._num}, {self._den})"

    def __str__(self):               # str(f) and print(f)
        if self._den == 1:
            return str(self._num)
        return f"{self._num}/{self._den}"

    def __eq__(self, other):
        o = Fraction._of(other)
        if o is None:
            return NotImplemented
        return (self._num, self._den) == (o._num, o._den)

    def __hash__(self):              # equal objects, equal hashes
        return hash((self._num, self._den))

    def __lt__(self, other):
        o = Fraction._of(other)
        if o is None:
            return NotImplemented
        return self._num * o._den < o._num * self._den

    def __add__(self, other):
        o = Fraction._of(other)
        if o is None:
            return NotImplemented
        return Fraction(self._num * o._den + o._num * self._den,
                        self._den * o._den)

    __radd__ = __add__               # 1 + f, and sum([...])

    def __float__(self):
        return self._num / self._den


if __name__ == "__main__":
    half, third = Fraction(1, 2), Fraction(2, 6)
    print(half + third, repr(third), half == Fraction(3, 6))
    print(sum([half, third, Fraction(1, 6)]), 1 + half, float(third))
    print(sorted([half, Fraction(1, 6), third]), max(half, third))
    print(len({Fraction(1, 2), Fraction(2, 4)}), "distinct in a set")

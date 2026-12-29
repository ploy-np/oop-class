# Reference counting: CPython frees an object the moment its last reference goes away.
import gc
import sys


class Square:
    def __init__(self, width):
        self.width = width

    def __del__(self):                   # runs when the object is freed (demo only)
        print("  freed Square", self.width)


s1 = Square(5)
print("refs:", sys.getrefcount(s1) - 1)  # -1: the call itself holds one more reference
s2 = s1
shapes = [s1]
print("refs:", sys.getrefcount(s1) - 1)
del s1
s2 = None
print("refs:", sys.getrefcount(shapes[0]) - 1)
shapes.clear()                           # last reference gone: freed right here
print("after clear")

a = Square(7)
a.me = a                                 # a cycle: the object refers to itself
del a                                    # count is still 1, so nothing is freed...
print("after del a")
gc.collect()                             # ...until the cycle collector runs
print("after gc.collect()")

# Version A after "add a triangle": the new branch went into area() and label(), but not perimeter()
import math

shapes = [
    {"kind": "circle", "r": 1},
    {"kind": "rectangle", "w": 3, "h": 2},
    {"kind": "square", "side": 2},
    {"kind": "triangle", "a": 3, "b": 4, "c": 5},
]

def area(s):
    if s["kind"] == "circle":
        return math.pi * s["r"] ** 2
    elif s["kind"] == "rectangle":
        return s["w"] * s["h"]
    elif s["kind"] == "square":
        return s["side"] ** 2
    elif s["kind"] == "triangle":
        p = (s["a"] + s["b"] + s["c"]) / 2
        return math.sqrt(p * (p - s["a"]) * (p - s["b"]) * (p - s["c"]))

def perimeter(s):
    if s["kind"] == "circle":
        return 2 * math.pi * s["r"]
    elif s["kind"] == "rectangle":
        return 2 * (s["w"] + s["h"])
    elif s["kind"] == "square":
        return 4 * s["side"]

def label(s):
    if s["kind"] == "circle":
        return f"circle r={s['r']}"
    elif s["kind"] == "rectangle":
        return f"rect {s['w']}x{s['h']}"
    elif s["kind"] == "square":
        return f"square {s['side']}"
    elif s["kind"] == "triangle":
        return f"tri {s['a']}-{s['b']}-{s['c']}"

for s in shapes:
    print(f"{label(s):<14} area {area(s):6.2f}  perimeter {perimeter(s):6.2f}")

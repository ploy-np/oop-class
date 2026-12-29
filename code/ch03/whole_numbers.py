# Is it a whole number? True is an int in Python, so isinstance alone lets it through.
for x in [3, 3.0, "3", True]:
    print(f"{x!r:<5} {isinstance(x, int)!s:<6} {type(x) is int}")

print(True + True)

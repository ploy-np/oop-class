# Two APIs for the same job: put a line of text on the screen.
# Both work. Which call can you read without opening the docs?

BLACK, PINK = (0, 0, 0), (224, 0, 108)


# ---- API A: everything positional, short names
def draw_text_a(s, t, x, y, f, sz, c, bg, w, a):
    print(f"A: {t!r} at ({x}, {y}) size {sz} width {w} align {a}")


# ---- API B: what you always give, then named options
def draw_text_b(screen, text, pos, *, size=24, color=BLACK, background=None,
                width=None, align="left"):
    print(f"B: {text!r} at {pos} size {size} width {width} align {align!r}")


draw_text_a(None, "Score: 120", 10, 10, None, 24, PINK, None, 200, 1)
draw_text_b(None, "Score: 120", (10, 10), color=PINK, width=200,
            align="center")

"""Run a pygame script headless with scripted input, for the Ch7 build.

    python pg_run.py spec.json

spec = {"script": "sprites.py", "cwd": "code/ch07", "frames": 120, "fps": 60, "seed": 7,
        "events": {"30": [["KEYDOWN", {"key": "K_SPACE"}]], ...},     # frame -> events
        "held": {"K_RIGHT": [10, 80]},                                   # key held for frames [a, b)
        "shots": {"60": "/abs/path/shot.png"},                          # frame -> screenshot
        "mouse": [[0, 100, 100], [60, 400, 300]]}                       # optional: pointer path, frame -> (x, y)

The clock is fake (every tick is exactly 1000/fps ms and never sleeps), so runs are
deterministic. After the last frame the script receives QUIT. Its stdout is passed through.
"""
import json
import os
import random
import runpy
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import pygame  # noqa: E402

spec = json.load(open(sys.argv[1]))
os.chdir(spec["cwd"])
sys.path.insert(0, os.getcwd())
random.seed(spec.get("seed", 7))
FPS = spec.get("fps", 60)
frame = 0
real_get, real_flip, real_update = pygame.event.get, pygame.display.flip, pygame.display.update


def make(kind, attrs):
    attrs = {k: (getattr(pygame, v) if isinstance(v, str) and v.startswith("K_") else tuple(v) if isinstance(v, list) else v)
             for k, v in attrs.items()}
    if kind.startswith("MOUSE"):
        attrs.setdefault("button", 1)
        attrs.setdefault("rel", (0, 0))
        attrs.setdefault("buttons", (0, 0, 0))
    if kind.startswith("KEY"):
        attrs.setdefault("mod", 0)
        attrs.setdefault("unicode", "")
        attrs.setdefault("scancode", 0)
    return pygame.event.Event(getattr(pygame, kind), **attrs)


def fake_get(*a, **k):
    global frame
    frame += 1
    real_get()
    if frame >= spec["frames"]:
        return [pygame.event.Event(pygame.QUIT)]
    return [make(kind, attrs) for kind, attrs in spec.get("events", {}).get(str(frame), [])]


class Keys:
    def __getitem__(self, key):
        return any(getattr(pygame, name) == key and a <= frame < b for name, (a, b) in spec.get("held", {}).items())


def mouse_pos():
    """The scripted pointer: linear between the [frame, x, y] key points of spec["mouse"]."""
    path = spec["mouse"]
    if frame <= path[0][0]:
        return tuple(path[0][1:])
    for (f0, x0, y0), (f1, x1, y1) in zip(path, path[1:]):
        if f0 <= frame <= f1:
            t = (frame - f0) / (f1 - f0)
            return round(x0 + t * (x1 - x0)), round(y0 + t * (y1 - y0))
    return tuple(path[-1][1:])


class FakeClock:
    def tick(self, fps=0):
        return 1000 / FPS

    def get_fps(self):
        return FPS


def shot():
    path = spec.get("shots", {}).get(str(frame))
    if path:
        pygame.image.save(pygame.display.get_surface(), path)


def fake_flip():
    real_flip()
    shot()


def fake_update(*a):
    real_update(*a)
    shot()


pygame.event.get = fake_get
pygame.key.get_pressed = lambda: Keys()
pygame.time.Clock = FakeClock
if spec.get("mouse"):
    pygame.mouse.get_pos = mouse_pos
pygame.display.flip = fake_flip
pygame.display.update = fake_update
try:
    runpy.run_path(spec["script"], run_name="__main__")
except SystemExit:
    pass

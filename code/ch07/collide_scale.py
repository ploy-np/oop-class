# How much of a 60 fps frame (16.7 ms) do collision checks cost as a game grows?
#   spritecollide(player, group): one sprite against n            -> n checks
#   groupcollide(bullets, enemies): every bullet against every enemy -> n × n checks
#   grid_collide: put enemies in 64-px cells; a bullet checks only the enemies in its own cells
import random
import time

import pygame

FRAME_MS = 1000 / 60


def cells(rect, size):
    """The grid cells a rect touches."""
    xs = range(rect.left // size, (rect.right - 1) // size + 1)
    ys = range(rect.top // size, (rect.bottom - 1) // size + 1)
    return [(cx, cy) for cx in xs for cy in ys]


def grid_collide(group_a, group_b, size=64):
    """Same answer as groupcollide(group_a, group_b, False, False), without checking every pair."""
    grid = {}
    for b in group_b:
        for cell in cells(b.rect, size):
            grid.setdefault(cell, []).append(b)
    hits = {}
    for a in group_a:
        near = {b for cell in cells(a.rect, size) for b in grid.get(cell, ())}
        found = {b for b in near if a.rect.colliderect(b.rect)}
        if found:
            hits[a] = found
    return hits


def sprites(n, size, rng):
    group = pygame.sprite.Group()
    for _ in range(n):
        s = pygame.sprite.Sprite()
        s.rect = pygame.Rect(rng.randrange(1600), rng.randrange(900), size, size)
        group.add(s)
    return group


def ms_per_call(fn, repeat=5):
    best = float("inf")
    for _ in range(repeat):                       # best of 5: less noise from the rest of the machine
        start = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - start)
    return best * 1000


def main():
    rng = random.Random(7)
    print(f"{'n':>5}  {'player vs n':>11}  {'groupcollide':>12}  {'pairs':>9}  {'of a frame':>10}  {'grid':>8}")
    for n in (50, 200, 800, 1600):
        enemies, bullets = sprites(n, 20, rng), sprites(n, 4, rng)
        player = next(iter(sprites(1, 24, rng)))
        expected = {a: set(bs) for a, bs in pygame.sprite.groupcollide(bullets, enemies, False, False).items()}
        assert grid_collide(bullets, enemies) == expected          # the same hits, found faster
        one = ms_per_call(lambda: pygame.sprite.spritecollide(player, enemies, False))
        pairs = ms_per_call(lambda: pygame.sprite.groupcollide(bullets, enemies, False, False))
        grid = ms_per_call(lambda: grid_collide(bullets, enemies))
        print(f"{n:>5}  {one:>8.3f} ms  {pairs:>9.2f} ms  {n * n:>9,}  {pairs / FRAME_MS:>10.0%}  {grid:>5.2f} ms")


if __name__ == "__main__":
    main()

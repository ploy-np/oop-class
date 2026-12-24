# A ball that knows how to move and draw itself.
import random

import pygame

COLORS = [(224, 0, 108), (26, 43, 76), (0, 150, 136), (255, 179, 0)]


class Ball:
    def __init__(self, x, y, vx, vy, radius=20, color=COLORS[0]):
        self.x, self.y = x, y          # position, pixels
        self.vx, self.vy = vx, vy      # velocity, pixels per second
        self.radius = radius
        self.color = color

    def update(self, dt, width, height):
        self.x += self.vx * dt
        self.y += self.vy * dt
        r = self.radius
        if not r <= self.x <= width - r:       # hit a side: bounce
            self.vx = -self.vx
            self.x = min(max(self.x, r), width - r)
        if not r <= self.y <= height - r:
            self.vy = -self.vy
            self.y = min(max(self.y, r), height - r)

    def draw(self, surface):
        center = (round(self.x), round(self.y))
        pygame.draw.circle(surface, self.color, center, self.radius)

    @classmethod
    def random(cls, width, height):
        r = random.randint(10, 30)
        vx, vy = (random.choice([-1, 1]) * random.uniform(100, 250)
                  for _ in range(2))
        x = random.uniform(r, width - r)
        y = random.uniform(r, height - r)
        return cls(x, y, vx, vy, r, random.choice(COLORS))

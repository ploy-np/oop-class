# Version A: five bouncing balls kept in parallel lists (Ch2's bank v4).
import random

import pygame

WIDTH, HEIGHT, FPS, N, R = 640, 360, 60, 5, 20
PINK = (224, 0, 108)


def speed():
    return random.choice([-1, 1]) * random.uniform(100, 250)


pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
xs = [random.uniform(R, WIDTH - R) for i in range(N)]
ys = [random.uniform(R, HEIGHT - R) for i in range(N)]
vxs = [speed() for i in range(N)]
vys = [speed() for i in range(N)]

running = True
while running:
    dt = clock.tick(FPS) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    for i in range(N):
        xs[i] += vxs[i] * dt
        ys[i] += vys[i] * dt
        if xs[i] < R or xs[i] > WIDTH - R:
            vxs[i] = -vxs[i]
        if ys[i] < R or ys[i] > HEIGHT - R:
            vys[i] = -vys[i]
    screen.fill((245, 247, 250))
    for i in range(N):
        pygame.draw.circle(screen, PINK, (xs[i], ys[i]), R)
    pygame.display.flip()

pygame.quit()

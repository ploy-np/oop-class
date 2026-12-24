# Version B: each ball is an object. Click to add a ball.
import pygame

from ball import Ball

WIDTH, HEIGHT, FPS = 640, 360, 60

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
balls = [Ball.random(WIDTH, HEIGHT) for _ in range(5)]

running = True
while running:
    dt = clock.tick(FPS) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            balls.append(Ball(*event.pos, vx=180, vy=-140))
    for ball in balls:
        ball.update(dt, WIDTH, HEIGHT)
    screen.fill((245, 247, 250))
    for ball in balls:
        ball.draw(screen)
    pygame.display.flip()

pygame.quit()

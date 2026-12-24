# The smallest useful pygame program: events -> update -> draw -> tick.
import pygame

WIDTH, HEIGHT, FPS = 640, 360, 60
SPEED = 300                          # pixels per SECOND, not per frame
PINK, NAVY = (224, 0, 108), (26, 43, 76)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
pos = pygame.Vector2(300, 160)       # exact position (floats)
color = PINK

running = True
while running:
    dt = clock.tick(FPS) / 1000      # seconds since the last frame
    # 1. events: things that HAPPENED, once each
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            color = NAVY if color == PINK else PINK
    # 2. update: state that holds right now (keys held down)
    keys = pygame.key.get_pressed()
    pos.x += (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * SPEED * dt
    pos.y += (keys[pygame.K_DOWN] - keys[pygame.K_UP]) * SPEED * dt
    # 3. draw the whole frame, then show it
    screen.fill((245, 247, 250))
    pygame.draw.rect(screen, color, (*pos, 40, 40), border_radius=8)
    pygame.display.flip()

pygame.quit()

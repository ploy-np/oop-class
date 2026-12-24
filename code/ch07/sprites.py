# pygame.sprite: one Group updates and draws sprites of different classes.
import random

import pygame

WIDTH, HEIGHT, FPS = 640, 360, 60
NAVY, PINK, GOLD = (26, 43, 76), (224, 0, 108), (255, 179, 0)


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((36, 36))
        self.image.fill(NAVY)
        self.rect = self.image.get_rect(center=(WIDTH // 2, HEIGHT - 40))

    def update(self, dt):                  # moves with the arrow keys
        keys = pygame.key.get_pressed()
        dx = keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]
        self.rect.x += round(dx * 320 * dt)
        self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))


class Coin(pygame.sprite.Sprite):
    def __init__(self, x):
        super().__init__()
        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        pygame.draw.circle(self.image, GOLD, (10, 10), 10)
        self.rect = self.image.get_rect(center=(x, -10))
        self.y = float(self.rect.y)

    def update(self, dt):                  # falls straight down
        self.y += 120 * dt
        self.rect.y = round(self.y)
        if self.rect.top > HEIGHT:
            self.kill()                    # leave every group


class Bouncer(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((28, 28), pygame.SRCALPHA)
        pygame.draw.circle(self.image, PINK, (14, 14), 14)
        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.Vector2(x, y)
        self.vel = pygame.Vector2(170, 130)

    def update(self, dt):                  # bounces off the walls
        self.pos += self.vel * dt
        if not 14 <= self.pos.x <= WIDTH - 14:
            self.vel.x = -self.vel.x
        if not 14 <= self.pos.y <= HEIGHT - 14:
            self.vel.y = -self.vel.y
        self.rect.center = (round(self.pos.x), round(self.pos.y))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    player = Player()
    coins = pygame.sprite.Group(Coin(x) for x in (120, 320, 520))
    hazards = pygame.sprite.Group(Bouncer(100, 100))
    everything = pygame.sprite.Group(player, *coins, *hazards)
    score, running = 0, True
    while running:
        dt = clock.tick(FPS) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        if random.random() < 0.02:         # about one coin a second
            coin = Coin(random.randint(20, WIDTH - 20))
            coins.add(coin)
            everything.add(coin)
        everything.update(dt)              # each runs ITS OWN update
        caught = pygame.sprite.spritecollide(player, coins, True)
        score += len(caught)
        if pygame.sprite.spritecollideany(player, hazards):
            print("hit by a bouncer!")
            running = False
        screen.fill((245, 247, 250))
        everything.draw(screen)            # blit each image at its rect
        pygame.display.flip()
    print("score", score)
    pygame.quit()


if __name__ == "__main__":
    main()

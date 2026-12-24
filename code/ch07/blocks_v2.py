# collecting_blocks.py, redesigned: speeds in px/s × dt, gold and pink blocks, a 20 s round,
# reset() instead of calling __init__ again, and rules you can test without a window (test_blocks.py).
import random

import pygame

WIDTH, HEIGHT = 700, 500
WHITE, NAVY, GOLD, PINK = (255, 255, 255), (26, 43, 76), (249, 168, 37), (224, 0, 108)


class Block(pygame.sprite.Sprite):
    """A falling block worth some points. Collected or fallen off, it starts again above the window."""

    def __init__(self, color, points, rng, speed=60):
        super().__init__()
        self.image = pygame.Surface((20, 20))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.points = points
        self.speed = speed                         # pixels per second
        self.rng = rng
        self.respawn(lowest=HEIGHT)                # at the start: anywhere down to the bottom

    def respawn(self, lowest=0):
        self.rect.x = self.rng.randrange(WIDTH - self.rect.width)
        self.y = float(self.rng.randrange(-300, lowest - self.rect.height))
        self.rect.y = round(self.y)

    def update(self, dt):
        self.y += self.speed * dt
        if self.y > HEIGHT:
            self.respawn()
        self.rect.y = round(self.y)


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((24, 24))
        self.image.fill(NAVY)
        self.rect = self.image.get_rect(center=(WIDTH // 2, HEIGHT - 60))


class Game:
    def __init__(self, n_gold=40, n_pink=8, seconds=20, rng=None):
        self.n_gold, self.n_pink, self.seconds = n_gold, n_pink, seconds
        self.rng = rng or random                    # any object with randrange: tests pass a seeded Random
        self.font = None                           # made on first draw: the rules need no font
        self.reset()

    def reset(self):
        self.score = 0
        self.collected = {"gold": 0, "pink": 0}
        self.time_left = self.seconds
        self.over = False
        self.player = Player()
        self.blocks = pygame.sprite.Group(
            [Block(GOLD, +1, self.rng) for _ in range(self.n_gold)] +
            [Block(PINK, -3, self.rng) for _ in range(self.n_pink)])

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.player.rect.center = event.pos
        elif event.type == pygame.MOUSEBUTTONDOWN and self.over:
            self.reset()

    def update(self, dt):
        if self.over:
            return
        self.blocks.update(dt)
        for block in pygame.sprite.spritecollide(self.player, self.blocks, False):
            self.score += block.points
            kind = "gold" if block.points > 0 else "pink"
            self.collected[kind] += 1
            block.respawn()
        self.time_left -= dt
        if self.time_left <= 0:
            self.over = True

    def summary(self):
        return f"score {self.score} ({self.collected['gold']} gold, {self.collected['pink']} pink)"

    def draw(self, screen):
        if self.font is None:
            self.font = pygame.font.SysFont("arial", 22, bold=True)
        screen.fill(WHITE)
        self.blocks.draw(screen)
        screen.blit(self.player.image, self.player.rect)
        hud = f"score {self.score}   time {max(0, self.time_left):4.1f}"
        screen.blit(self.font.render(hud, True, NAVY), (12, 10))
        if self.over:
            text = self.font.render("Time up! Click to play again", True, PINK)
            screen.blit(text, text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Collect the gold, avoid the pink")
    clock = pygame.time.Clock()
    game = Game()
    running = True
    while running:
        dt = clock.tick(60) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                game.handle_event(event)
        was_over = game.over
        game.update(dt)
        if game.over and not was_over:
            print("time up ·", game.summary())
        game.draw(screen)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()

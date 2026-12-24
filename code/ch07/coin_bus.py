# Observer from Ch6 in a game: collecting a coin publishes an event;
# the HUD, the sound and the achievements subscribe.
# The Player knows only the bus.
from collections import defaultdict

import pygame

WIDTH, HEIGHT, FPS = 640, 360, 60
NAVY, GOLD, BG = (26, 43, 76), (255, 179, 0), (245, 247, 250)


class EventBus:                      # the same class as in Ch6
    def __init__(self):
        self._subs = defaultdict(list)

    def subscribe(self, event, callback):
        self._subs[event].append(callback)

    def publish(self, event, **data):
        for callback in list(self._subs[event]):
            callback(**data)


class Player(pygame.sprite.Sprite):
    def __init__(self, bus):
        super().__init__()
        self.image = pygame.Surface((36, 36))
        self.image.fill(NAVY)
        self.rect = self.image.get_rect(center=(60, HEIGHT // 2))
        self.coins = 0
        self.bus = bus                   # not the HUD, not the sound

    def update(self, dt):
        keys = pygame.key.get_pressed()
        dx = keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]
        self.rect.x += round(dx * 240 * dt)

    def collect(self, coins):
        hits = pygame.sprite.spritecollide(self, coins, True)
        for _ in hits:
            self.coins += 1
            self.bus.publish("coin", total=self.coins)


class Coin(pygame.sprite.Sprite):
    def __init__(self, x):
        super().__init__()
        self.image = pygame.Surface((22, 22), pygame.SRCALPHA)
        pygame.draw.circle(self.image, GOLD, (11, 11), 11)
        self.rect = self.image.get_rect(center=(x, HEIGHT // 2))


class Hud:
    def __init__(self):
        self.text = "coins 0"

    def on_coin(self, total):
        self.text = f"coins {total}"
        print(f"  HUD    {self.text}")


class Achievements:
    def on_coin(self, total):
        if total == 3:
            print("  Achv   ★ collector")


def ding(total):
    print("  Sound  ♪ ding")


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock, font = pygame.time.Clock(), pygame.font.Font(None, 40)
    bus, hud = EventBus(), Hud()
    bus.subscribe("coin", hud.on_coin)
    bus.subscribe("coin", ding)
    bus.subscribe("coin", Achievements().on_coin)
    player = Player(bus)
    coins = pygame.sprite.Group(Coin(x) for x in (180, 300, 420))
    running = True
    while running:
        dt = clock.tick(FPS) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        player.update(dt)
        player.collect(coins)
        screen.fill(BG)
        coins.draw(screen)
        screen.blit(player.image, player.rect)
        screen.blit(font.render(hud.text, True, NAVY), (20, 20))
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()

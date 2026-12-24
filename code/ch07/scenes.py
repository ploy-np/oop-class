# State from Ch6, now in pygame: each scene handles events, updates and
# draws itself, and returns the scene that comes next.
from abc import ABC, abstractmethod

import pygame

WIDTH, HEIGHT, FPS = 640, 360, 60
NAVY, PINK, BG = (26, 43, 76), (224, 0, 108), (245, 247, 250)
WHITE = (255, 255, 255)


def pressed(event, key):
    return event.type == pygame.KEYDOWN and event.key == key


class Scene(ABC):
    def handle_event(self, event) -> "Scene":
        return self                          # default: stay

    def update(self, dt) -> "Scene":
        return self

    @abstractmethod
    def draw(self, screen, font): ...


class Menu(Scene):
    def handle_event(self, event):
        if pressed(event, pygame.K_RETURN):
            return Playing()
        return self

    def draw(self, screen, font):
        screen.fill(NAVY)
        text(screen, font, "TAP TAP  ·  press Enter", WHITE)


class Playing(Scene):
    def __init__(self):
        self.score, self.time_left = 0, 5.0  # only Playing needs them

    def handle_event(self, event):
        if pressed(event, pygame.K_SPACE):
            self.score += 1
        elif pressed(event, pygame.K_p):
            return Paused(self)
        return self

    def update(self, dt):
        self.time_left -= dt
        if self.time_left <= 0:
            return GameOver(self.score)
        return self

    def draw(self, screen, font):
        screen.fill(BG)
        msg = f"score {self.score}   time {self.time_left:.1f}"
        text(screen, font, msg, NAVY)


class Paused(Scene):
    def __init__(self, playing):
        self.playing = playing               # the scene to go back to

    def handle_event(self, event):
        return self.playing if pressed(event, pygame.K_p) else self

    def draw(self, screen, font):
        self.playing.draw(screen, font)      # the frozen game below
        text(screen, font, "PAUSED · p to resume", PINK, dy=60)


class GameOver(Scene):
    def __init__(self, score):
        self.score = score

    def handle_event(self, event):
        return Menu() if pressed(event, pygame.K_RETURN) else self

    def draw(self, screen, font):
        screen.fill(PINK)
        msg = f"GAME OVER · {self.score} taps · Enter"
        text(screen, font, msg, WHITE)


def text(screen, font, s, color, dy=0):
    img = font.render(s, True, color)
    screen.blit(img, img.get_rect(center=(WIDTH // 2, HEIGHT // 2 + dy)))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock, font = pygame.time.Clock(), pygame.font.Font(None, 44)
    scene = Menu()
    while True:
        dt = clock.tick(FPS) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            scene = scene.handle_event(event)
        scene = scene.update(dt)
        scene.draw(screen, font)
        pygame.display.flip()


if __name__ == "__main__":
    main()

# platform_moving.py, redesigned: a Camera instead of shift_world, levels as data, no isinstance,
# no back-references. The same keys give the same frames as the original (the Ch7 build checks it).
import pygame

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600
BLUE, GREEN, RED = (0, 0, 255), (0, 255, 0), (255, 0, 0)

# Each level is data. end_x is in world coordinates: run past it to reach the next level.
LEVELS = [
    {"end_x": 2420,
     "platforms": [(210, 70, 500, 500), (210, 70, 800, 400),
                   (210, 70, 1000, 500), (210, 70, 1120, 280)],
     "moving": [{"size": (70, 40), "pos": (1350, 280),
                 "change_x": 1, "left": 1350, "right": 1600}]},
    {"end_x": 1920,
     "platforms": [(210, 70, 500, 550), (210, 70, 800, 400),
                   (210, 70, 1000, 500), (210, 70, 1120, 280)],
     "moving": [{"size": (70, 70), "pos": (1500, 300),
                 "change_y": -1, "top": 100, "bottom": 550}]},
]


class Platform(pygame.sprite.Sprite):
    """Something to stand on. change_x/y: how far it moves per frame (0 here), so a rider can move with it."""

    def __init__(self, width, height, x, y):
        super().__init__()
        self.image = pygame.Surface([width, height])
        self.image.fill(GREEN)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.change_x = 0
        self.change_y = 0


class MovingPlatform(Platform):
    """A platform that moves back and forth between its limits and shoves the player out of its way."""

    def __init__(self, size, pos, change_x=0, change_y=0, left=0, right=0, top=0, bottom=0):
        super().__init__(*size, *pos)
        self.change_x, self.change_y = change_x, change_y
        self.left, self.right, self.top, self.bottom = left, right, top, bottom

    def update(self, player):
        self.rect.x += self.change_x
        if self.rect.colliderect(player.rect):
            if self.change_x < 0:
                player.rect.right = self.rect.left
            else:
                player.rect.left = self.rect.right
        self.rect.y += self.change_y
        if self.rect.colliderect(player.rect):
            if self.change_y < 0:
                player.rect.bottom = self.rect.top
            else:
                player.rect.top = self.rect.bottom
        if self.change_y and (self.rect.bottom > self.bottom or self.rect.top < self.top):
            self.change_y *= -1
        if self.change_x and (self.rect.x < self.left or self.rect.x > self.right):
            self.change_x *= -1


class Player(pygame.sprite.Sprite):
    GRAVITY, JUMP, RUN = 0.35, -10, 6

    def __init__(self):
        super().__init__()
        self.image = pygame.Surface([40, 60])
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.change_x = 0
        self.change_y = 0

    def update(self, platforms):
        self.fall()
        self.rect.x += self.change_x
        for block in pygame.sprite.spritecollide(self, platforms, False):
            if self.change_x > 0:
                self.rect.right = block.rect.left
            elif self.change_x < 0:
                self.rect.left = block.rect.right
        self.rect.y += self.change_y
        for block in pygame.sprite.spritecollide(self, platforms, False):
            if self.change_y > 0:
                self.rect.bottom = block.rect.top
            elif self.change_y < 0:
                self.rect.top = block.rect.bottom
            self.change_y = 0
            self.rect.x += block.change_x          # ride along: 0 for a still platform

    def fall(self):
        self.change_y = 1 if self.change_y == 0 else self.change_y + self.GRAVITY
        if self.rect.y >= SCREEN_HEIGHT - self.rect.height and self.change_y >= 0:
            self.change_y = 0
            self.rect.y = SCREEN_HEIGHT - self.rect.height

    def jump(self, platforms):
        self.rect.y += 2                           # is there something just below my feet?
        below = pygame.sprite.spritecollide(self, platforms, False)
        self.rect.y -= 2
        if below or self.rect.bottom >= SCREEN_HEIGHT:
            self.change_y = self.JUMP

    def go(self, direction):                       # -1 left, 0 stop, +1 right
        self.change_x = direction * self.RUN


class Camera:
    """Which part of the world is on screen. Sprites keep world coordinates; only drawing uses the offset."""

    def __init__(self, left=120, right=500):
        self.x = 0
        self.left, self.right = left, right

    def follow(self, target):
        if target.right - self.x >= self.right:
            self.x = target.right - self.right
        if target.left - self.x <= self.left:
            self.x = target.left - self.left

    def apply(self, rect):
        return rect.move(-self.x, 0)


class Level:
    def __init__(self, spec):
        self.end_x = spec["end_x"]
        self.platforms = pygame.sprite.Group()
        for width, height, x, y in spec["platforms"]:
            self.platforms.add(Platform(width, height, x, y))
        for kwargs in spec["moving"]:
            self.platforms.add(MovingPlatform(**kwargs))

    def update(self, player):
        self.platforms.update(player)              # a still platform's update does nothing

    def draw(self, screen, camera):
        screen.fill(BLUE)
        for platform in self.platforms:
            screen.blit(platform.image, camera.apply(platform.rect))


class Game:
    def __init__(self, levels=LEVELS):
        self.levels = [Level(spec) for spec in levels]
        self.number = 0
        self.player = Player()
        self.player.rect.topleft = (340, SCREEN_HEIGHT - self.player.rect.height)
        self.camera = Camera()
        self.running = True

    @property
    def level(self):
        return self.levels[self.number]

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                self.player.go(-1)
            elif event.key == pygame.K_RIGHT:
                self.player.go(+1)
            elif event.key == pygame.K_UP:
                self.player.jump(self.level.platforms)
        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_LEFT and self.player.change_x < 0:
                self.player.go(0)
            if event.key == pygame.K_RIGHT and self.player.change_x > 0:
                self.player.go(0)

    def update(self):
        self.player.update(self.level.platforms)
        self.level.update(self.player)
        self.camera.follow(self.player.rect)
        if self.player.rect.x > self.level.end_x:
            if self.number + 1 < len(self.levels):
                self.number += 1
                self.player.rect.x = 120
                self.camera = Camera()
                print(f"level {self.number + 1}")
            else:
                print("the end")
                self.running = False

    def draw(self, screen):
        self.level.draw(screen, self.camera)
        screen.blit(self.player.image, self.camera.apply(self.player.rect))


def main():
    pygame.init()
    screen = pygame.display.set_mode([SCREEN_WIDTH, SCREEN_HEIGHT])
    pygame.display.set_caption("Platformer v2")
    clock = pygame.time.Clock()
    game = Game()
    while game.running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game.running = False
            else:
                game.handle_event(event)
        game.update()
        game.draw(screen)
        clock.tick(60)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()

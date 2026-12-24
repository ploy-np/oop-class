# Two Buttons with callbacks: the main loop only passes events along.
import pygame

from button import Button


class Counter:
    def __init__(self):
        self.count = 0

    def add_one(self):
        self.count += 1
        print("+1 clicked, count =", self.count)

    def reset(self):
        self.count = 0
        print("reset clicked, count =", self.count)


pygame.init()
screen = pygame.display.set_mode((640, 360))
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)
counter = Counter()
buttons = [
    Button((120, 150, 160, 60), "+1", on_click=counter.add_one),
    Button((360, 150, 160, 60), "Reset", on_click=counter.reset),
]

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        for button in buttons:
            button.handle_event(event)
    screen.fill((245, 247, 250))
    for button in buttons:
        button.draw(screen, font)
    text = font.render(f"count = {counter.count}", True, (26, 43, 76))
    screen.blit(text, (250, 260))
    pygame.display.flip()
    clock.tick(60)

pygame.quit()

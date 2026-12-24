# Naive clicks: the main loop checks every button itself.
import pygame

pygame.init()
screen = pygame.display.set_mode((640, 360))
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)
plus_rect = pygame.Rect(120, 150, 160, 60)
reset_rect = pygame.Rect(360, 150, 160, 60)
count = 0

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONUP:
            if plus_rect.collidepoint(event.pos):
                count += 1
                print("+1 clicked, count =", count)
            elif reset_rect.collidepoint(event.pos):
                count = 0
                print("reset clicked, count =", count)
    screen.fill((245, 247, 250))
    for rect, text in ((plus_rect, "+1"), (reset_rect, "Reset")):
        pygame.draw.rect(screen, (26, 43, 76), rect, border_radius=10)
        label = font.render(text, True, (255, 255, 255))
        screen.blit(label, label.get_rect(center=rect.center))
    pygame.display.flip()
    clock.tick(60)

pygame.quit()

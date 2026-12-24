# A button that owns its click logic: a small state machine, plus a callback.
import pygame

UP, DOWN, TEXT = (26, 43, 76), (224, 0, 108), (255, 255, 255)
MOUSE_EVENTS = (pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION,
                pygame.MOUSEBUTTONUP)


class Button:
    IDLE, ARMED, DISARMED = "idle", "armed", "disarmed"

    def __init__(self, rect, text, on_click=None):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.on_click = on_click          # a function to call later
        self.state = Button.IDLE

    def handle_event(self, event):
        """True if this event completes a click (then call on_click)."""
        if event.type not in MOUSE_EVENTS:
            return False
        inside = self.rect.collidepoint(event.pos)
        if self.state == Button.IDLE:
            if event.type == pygame.MOUSEBUTTONDOWN and inside:
                self.state = Button.ARMED
        elif self.state == Button.ARMED:
            if event.type == pygame.MOUSEBUTTONUP:
                self.state = Button.IDLE
                if inside:
                    if self.on_click is not None:
                        self.on_click()
                    return True
            elif not inside:
                self.state = Button.DISARMED
        elif self.state == Button.DISARMED:
            if event.type == pygame.MOUSEBUTTONUP:
                self.state = Button.IDLE
            elif inside:
                self.state = Button.ARMED
        return False

    def draw(self, surface, font):
        color = DOWN if self.state == Button.ARMED else UP
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        label = font.render(self.text, True, TEXT)
        surface.blit(label, label.get_rect(center=self.rect.center))

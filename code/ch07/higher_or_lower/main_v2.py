# Higher or Lower, refactored. The rules live in hol_model.py; this file
# draws the model, plays sounds when told, and turns clicks into calls.
import sys

import pygame
import pygwidgets

from hol_model import FULL_DECK, HigherOrLower

WINDOW_WIDTH, WINDOW_HEIGHT, FPS = 1000, 600, 30
WHITE = (255, 255, 255)


class TableView:
    """Draws the cards and texts. Listens to the model; never changes it."""

    def __init__(self, window, model):
        self.window, self.model = window, model
        self.back = pygame.image.load("images/BackOfCard.png")
        self.fronts = {name: pygame.image.load(f"images/{name}.png")
                       for name, _ in FULL_DECK}
        self.score_text = pygwidgets.DisplayText(
            window, (450, 164), "", fontSize=36, textColor=WHITE,
            justified="right")
        self.message = pygwidgets.DisplayText(
            window, (50, 460), "", width=900, fontSize=36,
            textColor=WHITE, justified="center")
        self.sounds = {True: pygame.mixer.Sound("sounds/ding.wav"),
                       False: pygame.mixer.Sound("sounds/loser.wav")}
        model.subscribe("new_round", self.on_new_round)
        model.subscribe("guess", self.on_guess)
        self.on_new_round(model.current[0])

    def on_new_round(self, card):
        self.message.setValue(f"Starting card is {card}. "
                              "Will the next card be higher or lower?")

    def on_guess(self, choice, card, correct):
        if correct:
            self.message.setValue(f"Yes, the {card} was {choice}")
        else:
            self.message.setValue(f"No, the {card} was not {choice}")
        self.sounds[correct].play()

    def draw(self):
        for i, (name, _) in enumerate(self.model.cards):
            face_up = i < self.model.shown
            image = self.fronts[name] if face_up else self.back
            self.window.blit(image, (75 + 110 * i, 300))
        self.score_text.setValue(f"Score: {self.model.score}")
        self.score_text.draw()
        self.message.draw()


def main():
    pygame.init()
    window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()
    model = HigherOrLower()
    view = TableView(window, model)
    background = pygwidgets.Image(window, (0, 0), "images/background.png")

    def on_button(nickname):           # pygwidgets passes the nickname
        if nickname == "new":
            model.new_round()
        elif nickname == "quit":
            pygame.quit()
            sys.exit()
        else:
            model.guess(nickname)      # "higher" or "lower"

    def button(x, y, text, nickname, w, h):
        return pygwidgets.TextButton(window, (x, y), text, width=w,
                                     height=h, nickname=nickname,
                                     callBack=on_button)

    buttons = [button(20, 530, "New Game", "new", 100, 45),
               button(880, 530, "Quit", "quit", 100, 45),
               button(340, 520, "Lower", "lower", 120, 55),
               button(540, 520, "Higher", "higher", 120, 55)]
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                on_button("quit")
            for b in buttons:
                b.handleEvent(event)
        for b in buttons[2:]:          # no guessing after the last card
            if model.is_over:
                b.disable()
            else:
                b.enable()
        background.draw()
        view.draw()
        for b in buttons:
            b.draw()
        pygame.display.update()
        clock.tick(FPS)


if __name__ == "__main__":
    main()

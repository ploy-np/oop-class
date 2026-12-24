# Higher or Lower, the rules only: no window, no images, no sounds.
import random
from collections import defaultdict

RANKS = {"Ace": 1, "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7,
         "8": 8, "9": 9, "10": 10, "Jack": 11, "Queen": 12, "King": 13}
SUITS = ("Diamonds", "Clubs", "Hearts", "Spades")
FULL_DECK = [(f"{rank} of {suit}", value)
             for suit in SUITS for rank, value in RANKS.items()]


class HigherOrLower:
    N_CARDS, POINTS_CORRECT, POINTS_WRONG = 8, 15, 10

    def __init__(self, deck=FULL_DECK, shuffle=random.shuffle):
        self._deck, self._shuffle = list(deck), shuffle
        self._subs = defaultdict(list)
        self.score = 100
        self.new_round()

    def subscribe(self, event, callback):   # "new_round" or "guess"
        self._subs[event].append(callback)

    def _publish(self, event, **data):
        for callback in self._subs[event]:
            callback(**data)

    def new_round(self):
        cards = self._deck.copy()
        self._shuffle(cards)
        self.cards = cards[:self.N_CARDS]
        self.shown = 1                      # cards face up
        self._publish("new_round", card=self.current[0])

    @property
    def current(self):
        return self.cards[self.shown - 1]

    @property
    def is_over(self):
        return self.shown == self.N_CARDS

    def guess(self, choice):                # "higher" or "lower"
        if self.is_over:
            raise RuntimeError("the round is over: call new_round()")
        old, new = self.current, self.cards[self.shown]
        self.shown += 1
        if choice == "higher":
            correct = new[1] > old[1]
        else:
            correct = new[1] < old[1]
        if correct:
            self.score += self.POINTS_CORRECT
        else:
            self.score -= self.POINTS_WRONG
        self._publish("guess", choice=choice, card=new[0],
                      correct=correct)
        return correct


if __name__ == "__main__":
    deck = [("5 of Clubs", 5), ("9 of Hearts", 9), ("2 of Spades", 2),
            ("2 of Hearts", 2), ("King of Clubs", 13),
            ("7 of Diamonds", 7), ("Ace of Spades", 1), ("8 of Clubs", 8)]
    game = HigherOrLower(deck, shuffle=lambda cards: None)  # keep order

    def show(choice, card, correct):
        print(f"{choice:<6} → {card:<14} {'✓' if correct else '✗'}")

    game.subscribe("guess", show)
    for choice in ["higher", "lower", "higher", "higher",
                   "lower", "lower", "higher"]:
        game.guess(choice)
    print("score", game.score, "· over:", game.is_over)

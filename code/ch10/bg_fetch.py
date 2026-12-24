# The shape of a project feature: Ch9's game_fetch.py in a real pygame window, with the worker thread
# and the queue inside a class. The loop never waits; it takes the result from the queue when it is there.
#   python bg_fetch.py            the loop keeps drawing while the scores load
#   python bg_fetch.py --block    the same fetch called inside the loop: the window freezes
import queue
import sys
import threading
import time

import pygame


def fetch_scores():
    """Stands in for requests.get(...).json() (Ch8): slow, and it may fail."""
    time.sleep(1.5)
    return [("ploy", 120), ("nat", 95), ("you", 80)]


class ScoreBoard:
    """Owns the background fetch. The loop only calls start() once and poll() every frame."""

    def __init__(self, fetch=fetch_scores):
        self.fetch = fetch
        self.results = queue.Queue()
        self.scores = None
        self.error = None

    def start(self):
        threading.Thread(target=self._work, daemon=True).start()

    def _work(self):                               # runs in the worker thread
        try:
            self.results.put(("ok", self.fetch()))
        except Exception as e:                     # report it to the loop: a thread's error is silent
            self.results.put(("error", e))

    def poll(self):                                # runs in the game loop: never waits
        try:
            kind, value = self.results.get_nowait()
        except queue.Empty:
            return False
        if kind == "ok":
            self.scores = value
        else:
            self.error = value
        return True


def main(block=False, seconds=2.5):
    pygame.init()
    screen = pygame.display.set_mode((480, 240))
    font = pygame.font.SysFont("arial", 22, bold=True)
    clock = pygame.time.Clock()
    board = ScoreBoard()
    start = last = time.perf_counter()
    frame, x, longest = 0, 0.0, 0.0
    while last - start < seconds:
        dt = clock.tick(60) / 1000
        frame += 1
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
        if frame == 30:                            # the player opens the high-score table
            print(f"frame {frame:3d}: fetch started")
            asked = time.perf_counter()
            if block:
                board.scores = board.fetch()       # the whole loop waits here
                print(f"frame {frame:3d}: scores arrived after {time.perf_counter() - asked:.1f} s")
            else:
                board.start()
        if board.poll():
            print(f"frame {frame:3d}: scores arrived after {time.perf_counter() - asked:.1f} s")
        x = (x + 200 * dt) % 480                   # something that must keep moving
        screen.fill((255, 255, 255))
        pygame.draw.circle(screen, (224, 0, 108), (int(x), 200), 14)
        text = "loading scores…" if board.scores is None else "  ".join(f"{n} {s}" for n, s in board.scores)
        screen.blit(font.render(text, True, (26, 43, 76)), (20, 20))
        pygame.display.flip()
        now = time.perf_counter()
        longest, last = max(longest, now - last), now
    print(f"{frame} frames in {seconds} s · longest frame {longest * 1000:.0f} ms")
    pygame.quit()


if __name__ == "__main__":
    main(block="--block" in sys.argv)

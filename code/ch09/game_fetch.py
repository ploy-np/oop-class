# A 30-fps "game loop" opens the leaderboard at frame 5; the high scores take 0.6 s to arrive.
import queue
import threading
import time

FPS = 30


def get_high_scores():
    time.sleep(0.6)                                      # a web request
    return [("ANN", 980), ("BEN", 870), ("CAT", 640)]


def fetch_into(inbox):
    inbox.put(get_high_scores())                         # runs in the worker thread


def run(background, seconds=1.0):
    inbox = queue.Queue()
    frames, longest, arrived = 0, 0.0, None
    start = last = time.perf_counter()
    while time.perf_counter() - start < seconds:
        if frames == 5:                       # the player opens the leaderboard
            if background:
                worker = threading.Thread(target=fetch_into, args=(inbox,), daemon=True)
                worker.start()
            else:
                fetch_into(inbox)                 # the loop waits here
        try:
            scores = inbox.get_nowait()       # never wait: just look
            arrived = frames
        except queue.Empty:
            pass
        frames += 1
        time.sleep(1 / FPS)                   # update + draw + tick
        now = time.perf_counter()
        longest, last = max(longest, now - last), now
    return frames, longest, arrived


if __name__ == "__main__":
    for background in (False, True):
        frames, longest, arrived = run(background)
        label = "background thread" if background else "fetch in the loop"
        print(f"{label:18}  frames in 1 s: {frames:2}   longest frame: {longest * 1000:3.0f} ms   scores at frame {arrived}")

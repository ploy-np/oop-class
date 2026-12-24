# Two threads: start() them, then join() them. 1 "minute" of cooking = 0.1 s.
import threading
import time


def cook(dish, minutes):
    me = threading.current_thread().name
    print(f"{me}: start {dish}")
    time.sleep(minutes / 10)        # the pot works; the cook waits
    print(f"{me}: {dish} ready")


start = time.perf_counter()
rice = threading.Thread(target=cook, args=("rice", 3), name="T-rice")
soup = threading.Thread(target=cook, args=("soup", 2), name="T-soup")
rice.start()
soup.start()
print("main: both started, now I wait")
rice.join()
soup.join()
print(f"main: dinner after {time.perf_counter() - start:.1f} s, not 0.5 s")

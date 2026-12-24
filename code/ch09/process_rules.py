# Three rules for process pools, seen in one run.
from concurrent.futures import ProcessPoolExecutor

hits = 0


def square(n):
    return n * n


def hit(_):
    global hits
    hits += 1                        # this process's own copy
    return hits


if __name__ == "__main__":                    # rule 1
    with ProcessPoolExecutor(max_workers=2) as pool:
        print("square:", list(pool.map(square, range(6))))
        try:
            print(list(pool.map(lambda n: n * n, range(6))))
        except Exception as e:                # rule 2
            print("lambda:", type(e).__name__)
        print("hit:   ", list(pool.map(hit, range(6))))      # rule 3
        print("main's hits =", hits)

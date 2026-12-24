# Count Pokémon types over several pages of results: shared state vs pure functions.
import threading
from collections import Counter

PAGES = [
    [("bulbasaur", ("grass", "poison")), ("charmander", ("fire",)), ("squirtle", ("water",))],
    [("pidgey", ("normal", "flying")), ("weedle", ("bug", "poison")), ("ekans", ("poison",))],
    [("pikachu", ("electric",)), ("vulpix", ("fire",)), ("oddish", ("grass", "poison"))],
]


# A. every thread updates one shared dict: needs a lock, and the order of updates matters
totals = {}
totals_lock = threading.Lock()


def count_into_totals(page):
    for _name, types in page:
        for t in types:
            with totals_lock:
                totals[t] = totals.get(t, 0) + 1


# B. a pure function: reads its input, returns a new value, changes nothing outside
def count_types(page):
    return Counter(t for _name, types in page for t in types)


def merge(counts):
    return sum(counts, Counter())


if __name__ == "__main__":
    threads = [threading.Thread(target=count_into_totals, args=(p,)) for p in PAGES]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print("A shared dict:", dict(sorted(totals.items())))
    print("B pure + merge:", dict(sorted(merge(map(count_types, PAGES)).items())))

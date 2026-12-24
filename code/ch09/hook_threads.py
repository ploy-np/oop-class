# The same 30 requests, one thread each: all of them wait at the same time.
import threading
import time

from pokeapi_fake import get_pokemon

pokedex = [None] * 30


def fetch(pokemon_id):
    # each thread fills its own slot of the list
    pokedex[pokemon_id - 1] = get_pokemon(pokemon_id)["name"]


start = time.perf_counter()
threads = [threading.Thread(target=fetch, args=(i,)) for i in range(1, 31)]
for t in threads:
    t.start()            # returns at once
for t in threads:
    t.join()             # wait for that thread to finish
elapsed = time.perf_counter() - start

print(", ".join(pokedex[:4]), "…", pokedex[-1])
print(f"{len(pokedex)} Pokémon in {elapsed:.2f} s")

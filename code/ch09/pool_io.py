# concurrent.futures: a pool of threads instead of one thread per job.
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from pokeapi_fake import get_pokemon


def name_of(pokemon_id):
    return get_pokemon(pokemon_id)["name"]


start = time.perf_counter()
with ThreadPoolExecutor(max_workers=10) as pool:      # 10 threads, reused
    names = list(pool.map(name_of, range(1, 31)))     # in input order
elapsed = time.perf_counter() - start
print(f"map: {len(names)} names in {elapsed:.2f} s, {names[0]} … {names[-1]}")

with ThreadPoolExecutor(max_workers=10) as pool:
    futures = {pool.submit(get_pokemon, i): i for i in [25, 999, 6]}
    for future in as_completed(futures):              # as they finish
        pokemon_id = futures[future]
        try:
            print(f"submit: #{pokemon_id} → {future.result()['name']}")
        except LookupError as e:                      # raised in the worker
            print(f"submit: #{pokemon_id} failed: {e}")

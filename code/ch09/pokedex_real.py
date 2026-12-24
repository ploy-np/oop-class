# The hook against the real PokéAPI (needs internet; no key). Run it live in class:
#     pip install requests
#     python pokedex_real.py
# Times vary with the network; the slides use pokeapi_fake.py so their numbers are repeatable.
import time
from concurrent.futures import ThreadPoolExecutor

import requests

URL = "https://pokeapi.co/api/v2/pokemon/{}"


def get_pokemon(session, pokemon_id):
    response = session.get(URL.format(pokemon_id), timeout=10)
    response.raise_for_status()
    return response.json()["name"]


if __name__ == "__main__":
    ids = range(1, 31)
    with requests.Session() as session:
        start = time.perf_counter()
        names = [get_pokemon(session, i) for i in ids]
        print(f"one at a time: {len(names)} in {time.perf_counter() - start:.2f} s")

        start = time.perf_counter()
        with ThreadPoolExecutor(max_workers=10) as pool:
            names = list(pool.map(lambda i: get_pokemon(session, i), ids))
        print(f"10 threads:    {len(names)} in {time.perf_counter() - start:.2f} s   ({names[0]} … {names[-1]})")

# Ch9's stand-in for https://pokeapi.co/api/v2/pokemon/<id>, now with an async twin.
# The same kind of answer after a fixed delay, with no network, so every timing is repeatable.
import asyncio
import time

LATENCY = 0.2      # seconds per request: a typical round trip to a web API

NAMES = ["bulbasaur", "ivysaur", "venusaur", "charmander", "charmeleon", "charizard",
         "squirtle", "wartortle", "blastoise", "caterpie", "metapod", "butterfree",
         "weedle", "kakuna", "beedrill", "pidgey", "pidgeotto", "pidgeot",
         "rattata", "raticate", "spearow", "fearow", "ekans", "arbok",
         "pikachu", "raichu", "sandshrew", "sandslash", "nidoran-f", "nidorina"]
TYPES = {1: "grass poison", 2: "grass poison", 3: "grass poison", 4: "fire", 5: "fire", 6: "fire flying",
         7: "water", 8: "water", 9: "water", 10: "bug", 11: "bug", 12: "bug flying", 13: "bug poison",
         14: "bug poison", 15: "bug poison", 16: "normal flying", 17: "normal flying", 18: "normal flying",
         19: "normal", 20: "normal", 21: "normal flying", 22: "normal flying", 23: "poison", 24: "poison",
         25: "electric", 26: "electric", 27: "ground", 28: "ground", 29: "poison", 30: "poison"}
SIZE = {1: (7, 69), 2: (10, 130), 3: (20, 1000), 4: (6, 85), 5: (11, 190), 6: (17, 905), 7: (5, 90),
        8: (10, 225), 9: (16, 855), 10: (3, 29), 11: (7, 99), 12: (11, 320), 13: (3, 32), 14: (6, 100),
        15: (10, 295), 16: (3, 18), 17: (11, 300), 18: (15, 395), 19: (3, 35), 20: (7, 185), 21: (3, 20),
        22: (12, 380), 23: (20, 69), 24: (35, 650), 25: (4, 60), 26: (8, 300), 27: (6, 120), 28: (10, 295),
        29: (4, 70), 30: (8, 200)}                       # (height in decimetres, weight in hectograms)


def pokemon_json(key):
    """PokéAPI's JSON for one Pokémon, by id or name (only the fields we use). LookupError if none."""
    pid = key if isinstance(key, int) else NAMES.index(key) + 1 if key in NAMES else 0
    if not 1 <= pid <= len(NAMES):
        raise LookupError(f"404 Not Found: pokemon/{key}")
    height, weight = SIZE[pid]
    return {"id": pid, "name": NAMES[pid - 1], "height": height, "weight": weight,
            "types": [{"slot": i + 1, "type": {"name": t}} for i, t in enumerate(TYPES[pid].split())]}


def get_pokemon(key, latency=LATENCY):
    """Blocking, like requests.get(url).json(): the whole thread waits."""
    time.sleep(latency)
    return pokemon_json(key)


async def aget_pokemon(key, latency=LATENCY):
    """Non-blocking, like (await client.get(url)).json() with httpx: only this coroutine waits."""
    await asyncio.sleep(latency)
    return pokemon_json(key)

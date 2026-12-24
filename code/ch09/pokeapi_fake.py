# A stand-in for https://pokeapi.co/api/v2/pokemon/<id>: the same kind of answer after a fixed
# delay, with no network, so every run (and every timing on the slides) is repeatable.
# pokedex_real.py does the same job against the real PokéAPI.
import time

LATENCY = 0.2      # seconds per request: a typical round trip to a web API

NAMES = ["bulbasaur", "ivysaur", "venusaur", "charmander", "charmeleon", "charizard",
         "squirtle", "wartortle", "blastoise", "caterpie", "metapod", "butterfree",
         "weedle", "kakuna", "beedrill", "pidgey", "pidgeotto", "pidgeot",
         "rattata", "raticate", "spearow", "fearow", "ekans", "arbok",
         "pikachu", "raichu", "sandshrew", "sandslash", "nidoran-f", "nidorina"]


def get_pokemon(pokemon_id):
    """Return {"id": …, "name": …} like the web API; raise LookupError for an unknown id."""
    time.sleep(LATENCY)                 # waiting for the server: the CPU has nothing to do
    if not 1 <= pokemon_id <= len(NAMES):
        raise LookupError(f"404 Not Found: pokemon/{pokemon_id}")
    return {"id": pokemon_id, "name": NAMES[pokemon_id - 1]}

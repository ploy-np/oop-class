# Hook: fetch 30 Pokémon, one request after another.
import time

from pokeapi_fake import get_pokemon

start, cpu_start = time.perf_counter(), time.process_time()
pokedex = []
for pokemon_id in range(1, 31):
    pokemon = get_pokemon(pokemon_id)      # wait 0.2 s, then the next
    pokedex.append(pokemon["name"])
elapsed = time.perf_counter() - start
cpu = time.process_time() - cpu_start

print(", ".join(pokedex[:4]), "…", pokedex[-1])
print(f"{len(pokedex)} Pokémon in {elapsed:.2f} s")
print(f"CPU busy for {cpu:.3f} s: the rest was waiting")

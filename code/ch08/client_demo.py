# Using the client: no URLs, no JSON, no status codes in sight.
from pokeclient import PokeClient, PokemonNotFound, PokeError

client = PokeClient()
for who in ["pikachu", 6, "Bulbasaur", "pikachuu"]:
    try:
        p = client.pokemon(who)
        print(f"#{p.id:<4} {p.name:<10} {'/'.join(p.types):<15} {p.height_m} m  {p.weight_kg} kg")
    except PokemonNotFound as e:
        print("not found:", e)
print(client.names(limit=5, offset=150))

slow = PokeClient(timeout=0.001)
try:
    slow.pokemon("mew")
except PokeError as e:
    print("PokeError:", e, "| caused by", type(e.__cause__).__name__)

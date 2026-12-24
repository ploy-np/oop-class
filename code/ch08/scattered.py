# Before wrapping: PokéAPI details leak into every part of the game.
import requests


def spawn_enemy(name):                         # in enemies.py
    data = requests.get("https://pokeapi.co/api/v2/pokemon/" + name).json()
    return {"name": data["name"], "hp": data["base_experience"]}


def show_card(name):                           # in ui.py
    r = requests.get(f"https://pokeapi.co/api/v2/pokemon/{name}", timeout=5)
    d = r.json()
    return f"{d['name']}: {d['height']} m tall"


def pokedex_page(n):                           # in pokedex.py
    r = requests.get("https://pokeapi.co/api/v2/pokemon?limit=" + str(n), timeout=5)
    if r.status_code != 200:
        return []
    return [p["name"] for p in r.json()["results"]]


print(spawn_enemy("pikachu"))
print(show_card("pikachu"))
print(pokedex_page(3))

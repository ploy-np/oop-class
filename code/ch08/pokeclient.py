# An Adapter: the rest of your program talks to PokeClient and gets Pokemon objects.
# It never sees URLs, status codes or PokéAPI's JSON layout.
from dataclasses import dataclass


@dataclass(frozen=True)
class Pokemon:
    id: int
    name: str
    types: tuple
    height_m: float
    weight_kg: float


class PokeError(Exception):
    """Something went wrong talking to PokéAPI."""


class PokemonNotFound(PokeError, LookupError):
    pass


class PokeClient:
    BASE_URL = "https://pokeapi.co/api/v2"

    def __init__(self, session=None, *, base_url=BASE_URL, timeout=5.0):
        if session is None:
            import requests             # only for the real network
            session = requests.Session()
        self._session = session         # injected: tests pass a fake
        self._base = base_url.rstrip("/")
        self._timeout = timeout

    def pokemon(self, name_or_id):
        """Return the Pokemon called `name_or_id` (a name or a number).

        Raises PokemonNotFound if there is none, PokeError if the API fails.
        """
        key = str(name_or_id).strip().lower()
        data = self._get(f"/pokemon/{key}", missing=key)
        return self._to_pokemon(data)

    def names(self, limit=20, offset=0):
        """One page of Pokémon names."""
        data = self._get(f"/pokemon?limit={limit}&offset={offset}")
        return [p["name"] for p in data["results"]]

    def _get(self, path, missing=None):
        try:
            r = self._session.get(self._base + path, timeout=self._timeout)
        except OSError as e:            # any network error
            raise PokeError(f"cannot reach PokéAPI: {type(e).__name__}") from e
        if r.status_code == 404 and missing is not None:
            raise PokemonNotFound(missing)
        if r.status_code != 200:
            raise PokeError(f"PokéAPI answered {r.status_code} for {path}")
        return r.json()

    @staticmethod
    def _to_pokemon(d):                 # their JSON -> our dataclass
        return Pokemon(
            id=d["id"],
            name=d["name"],
            types=tuple(t["type"]["name"] for t in d["types"]),
            height_m=d["height"] / 10,  # decimetres -> m
            weight_kg=d["weight"] / 10, # hectograms -> kg
        )

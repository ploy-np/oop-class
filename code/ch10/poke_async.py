# Ch8's PokeClient, async: the same Pokemon objects and errors, with httpx.AsyncClient and a Semaphore.
# Run it for real (needs internet and `pip install httpx`):   python poke_async.py pikachu eevee 150
import asyncio
import sys
from dataclasses import dataclass

import httpx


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


class AsyncPokeClient:
    BASE_URL = "https://pokeapi.co/api/v2"

    def __init__(self, http: httpx.AsyncClient, *, limit=5):
        self._http = http                    # injected: a fake in tests
        self._sem = asyncio.Semaphore(limit) # at most `limit` in flight

    async def pokemon(self, name_or_id):
        key = str(name_or_id).strip().lower()
        try:
            async with self._sem:
                r = await self._http.get(f"{self.BASE_URL}/pokemon/{key}")
        except httpx.TransportError as e:    # no connection, timeout
            raise PokeError(f"cannot reach PokéAPI: {type(e).__name__}") from e
        if r.status_code == 404:
            raise PokemonNotFound(key)
        if r.status_code != 200:
            raise PokeError(f"PokéAPI answered {r.status_code}")
        return self._to_pokemon(r.json())

    async def many(self, keys):
        return await asyncio.gather(*(self.pokemon(k) for k in keys))

    @staticmethod
    def _to_pokemon(d):                             # unchanged from Ch8
        return Pokemon(d["id"], d["name"],
                       tuple(t["type"]["name"] for t in sorted(d["types"], key=lambda t: t["slot"])),
                       d["height"] / 10, d["weight"] / 10)


async def main(keys):
    async with httpx.AsyncClient(timeout=5.0) as http:
        client = AsyncPokeClient(http, limit=5)
        for p in await client.many(keys):
            print(p)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:] or ["pikachu", "eevee", "150"]))

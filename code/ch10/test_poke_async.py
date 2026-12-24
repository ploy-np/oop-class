# Test AsyncPokeClient offline: httpx.MockTransport plays PokéAPI with a known delay and counts the load.
import asyncio
import time

import httpx
import pytest

from pokeapi_fake import pokemon_json
from poke_async import AsyncPokeClient, PokeError, Pokemon, PokemonNotFound


class FakeServer:
    def __init__(self, latency=0.05, status=None):
        self.latency, self.status = latency, status
        self.requests = self.in_flight = self.peak = 0

    async def handle(self, request):        # httpx calls this, not the network
        self.requests += 1
        self.in_flight += 1
        self.peak = max(self.peak, self.in_flight)
        await asyncio.sleep(self.latency)
        self.in_flight -= 1
        if self.status:
            return httpx.Response(self.status)
        key = request.url.path.rsplit("/", 1)[-1]
        key = int(key) if key.isdigit() else key
        try:
            return httpx.Response(200, json=pokemon_json(key))
        except LookupError:
            return httpx.Response(404)


def run(server, job, limit=5):
    async def go():
        transport = httpx.MockTransport(server.handle)
        async with httpx.AsyncClient(transport=transport) as http:
            return await job(AsyncPokeClient(http, limit=limit))
    return asyncio.run(go())


def test_returns_our_dataclass():
    p = run(FakeServer(), lambda c: c.pokemon(" Pikachu "))
    assert p == Pokemon(25, "pikachu", ("electric",), 0.4, 6.0)


@pytest.mark.parametrize("status, error", [(None, PokemonNotFound), (503, PokeError)])
def test_errors_are_ours(status, error):
    with pytest.raises(error):
        run(FakeServer(status=status), lambda c: c.pokemon("agumon"))


def test_never_more_than_limit_in_flight():
    server = FakeServer(latency=0.05)
    t0 = time.perf_counter()
    found = run(server, lambda c: c.many(range(1, 31)), limit=5)
    assert [p.id for p in found] == list(range(1, 31))
    assert server.requests == 30 and server.peak == 5
    assert time.perf_counter() - t0 < 0.6     # 6 waves of 0.05 s, not 30

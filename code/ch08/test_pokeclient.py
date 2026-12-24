# Tests for PokeClient with a fake session: no network, fast, always the same answer.
import pytest

from pokeclient import PokeClient, Pokemon, PokemonNotFound, PokeError

PIKACHU = {"id": 25, "name": "pikachu", "height": 4, "weight": 60,
           "types": [{"slot": 1, "type": {"name": "electric"}}]}


class FakeResponse:
    def __init__(self, status_code, data=None):
        self.status_code, self._data = status_code, data

    def json(self):
        return self._data


class FakeSession:
    """Answers from {url: (status, data)}; remembers the URLs."""

    def __init__(self, routes=None, error=None):
        self.routes, self.error, self.calls = routes or {}, error, []

    def get(self, url, timeout):
        self.calls.append(url)
        if self.error:
            raise self.error
        return FakeResponse(*self.routes.get(url, (404, None)))


BASE = "https://pokeapi.co/api/v2"


def test_converts_json_to_a_pokemon():
    session = FakeSession({BASE + "/pokemon/pikachu": (200, PIKACHU)})
    p = PokeClient(session).pokemon("Pikachu ")
    assert p == Pokemon(25, "pikachu", ("electric",), 0.4, 6.0)
    assert session.calls == [BASE + "/pokemon/pikachu"]


def test_missing_pokemon_raises_not_found():
    with pytest.raises(PokemonNotFound):
        PokeClient(FakeSession()).pokemon("pikachuu")


def test_network_error_becomes_poke_error():
    client = PokeClient(FakeSession(error=TimeoutError("slow")))
    with pytest.raises(PokeError, match="TimeoutError"):
        client.pokemon(25)


def test_server_error_is_not_not_found():
    session = FakeSession({BASE + "/pokemon/25": (503, None)})
    with pytest.raises(PokeError) as info:
        PokeClient(session).pokemon(25)
    assert not isinstance(info.value, PokemonNotFound)

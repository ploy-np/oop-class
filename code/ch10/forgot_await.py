# The most common async bug: calling a coroutine function without await.
import asyncio

from pokeapi_fake import aget_pokemon


async def describe(pokemon_id):
    data = aget_pokemon(pokemon_id)          # forgot await
    return f"#{data['id']} {data['name']}"


print(asyncio.run(describe(25)))

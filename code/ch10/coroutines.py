# async def makes a coroutine function. Calling it runs NOTHING: it builds a coroutine object.
import asyncio

from pokeapi_fake import aget_pokemon


async def describe(pokemon_id):
    data = await aget_pokemon(pokemon_id)    # pause; others may run
    return f"#{data['id']} {data['name']}"


c = describe(25)                         # nothing has run yet
print(type(c).__name__)
print(asyncio.run(c))                    # the loop runs it to the end

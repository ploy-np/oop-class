# When one request fails: gather vs gather(return_exceptions=True) vs TaskGroup.
import asyncio

from pokeapi_fake import aget_pokemon

JOBS = [(25, 0.2), (999, 0.2), (1, 0.5)]           # there is no Pokémon 999 in our API: 404


async def fetch(pokemon_id, latency):
    try:
        data = await aget_pokemon(pokemon_id, latency)
        print(f"   {pokemon_id}: ok")
        return data["name"]
    except asyncio.CancelledError:
        print(f"   {pokemon_id}: cancelled")
        raise                                      # always let cancellation through


async def main():
    print("gather")
    try:
        await asyncio.gather(*(fetch(i, s) for i, s in JOBS))
    except LookupError as e:
        print("   caught:", e)
    await asyncio.sleep(0.4)                       # ...but #1 was never stopped

    print("gather(return_exceptions=True)")
    jobs = [fetch(i, s) for i, s in JOBS]
    print("  ", await asyncio.gather(*jobs, return_exceptions=True))

    print("TaskGroup")
    try:
        async with asyncio.TaskGroup() as tg:
            for i, s in JOBS:
                tg.create_task(fetch(i, s))
    except* LookupError as group:
        print("   caught", group.exceptions)


asyncio.run(main())

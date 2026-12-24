# One blocking call inside a coroutine stalls EVERY coroutine.
import asyncio
import time

from pokeapi_fake import aget_pokemon, get_pokemon


async def bad(i):
    return get_pokemon(i)                          # time.sleep inside: blocks


async def fixed(i):
    return await asyncio.to_thread(get_pokemon, i) # runs in a thread


async def good(i):
    return await aget_pokemon(i)                   # truly async


async def run_ten(fn):
    t0 = time.perf_counter()
    await asyncio.gather(*(fn(i) for i in range(1, 11)))
    print(f"{fn.__name__:<6} 10 calls in {time.perf_counter() - t0:.2f} s")


for fn in (bad, fixed, good):
    asyncio.run(run_ten(fn))

# Two awaits in a row still run one after the other. gather (or tasks) run them together.
import asyncio
import time

from pokeapi_fake import aget_pokemon


async def main():
    t0 = time.perf_counter()
    a = await aget_pokemon(25)
    b = await aget_pokemon(1)
    print(f"await, await   {time.perf_counter() - t0:.2f} s")

    t0 = time.perf_counter()
    a, b = await asyncio.gather(aget_pokemon(25), aget_pokemon(1))
    print(f"gather         {time.perf_counter() - t0:.2f} s")

    t0 = time.perf_counter()
    ta = asyncio.create_task(aget_pokemon(25))   # starts now
    tb = asyncio.create_task(aget_pokemon(1))    # starts now
    a, b = await ta, await tb
    print(f"create_task    {time.perf_counter() - t0:.2f} s")


asyncio.run(main())

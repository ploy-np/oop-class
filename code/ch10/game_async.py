# A 60-fps game loop (no window) opens the Pokédex at frame 10: 30 Pokémon, at most 5 requests at a time.
import asyncio
import time

from async_worker import AsyncWorker
from pokeapi_fake import aget_pokemon

FPS = 60


async def load_pokedex():
    sem = asyncio.Semaphore(5)
    async def one(i):
        async with sem:
            return await aget_pokemon(i)
    return await asyncio.gather(*(one(i) for i in range(1, 31)))


def play(mode, seconds=2.0):
    worker = AsyncWorker() if mode == "worker" else None
    frames, longest, dex, arrived, future = 0, 0.0, None, None, None
    start = last = time.perf_counter()
    while time.perf_counter() - start < seconds:
        frames += 1
        if frames == 10:                                # opens the Pokédex
            if worker:
                future = worker.submit(load_pokedex())  # returns at once
            else:
                dex = asyncio.run(load_pokedex())       # the loop waits 1.2 s
                arrived = frames
        if future and future.done():                    # never waits: just looks
            dex, arrived, future = future.result(), frames, None
        # ... update and draw the world here ...
        time.sleep(max(0.0, 1 / FPS - (time.perf_counter() - last)))    # clock.tick(FPS)
        now = time.perf_counter()
        longest, last = max(longest, now - last), now
    if worker:
        worker.close()
    print(f"{mode:<8} {frames:>3} frames, longest {longest * 1000:4.0f} ms, Pokédex at frame {arrived}")


play("blocking")
play("worker")

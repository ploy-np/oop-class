# Two coroutines share ONE thread: each await lets the other one run.
import asyncio
import time

T0 = time.perf_counter()


def log(msg):
    print(f"{time.perf_counter() - T0:4.2f} s  {msg}")


async def job(name, steps, pause):
    for i in range(1, steps + 1):
        log(f"{name}: step {i}, then wait")
        await asyncio.sleep(pause)           # "wake me later"; others run now
    log(f"{name}: done")


async def main():
    await asyncio.gather(job("sprites", 3, 0.10), job("sounds", 2, 0.25))


asyncio.run(main())

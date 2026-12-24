# Give up on a slow server; cancel a task; cleanup still runs.
import asyncio
import time

from pokeapi_fake import aget_pokemon


async def save_game():
    try:
        print("   saving...")
        await asyncio.sleep(5)                   # a long write
        print("   saved")
    finally:
        print("   finally: close the file")      # runs even when cancelled


async def main():
    t0 = time.perf_counter()
    try:
        async with asyncio.timeout(0.5):
            await aget_pokemon(25, latency=3.0)  # a very slow server
    except TimeoutError:
        print(f"timeout: gave up after {time.perf_counter() - t0:.1f} s")

    task = asyncio.create_task(save_game())
    await asyncio.sleep(0.1)
    task.cancel()                                # e.g. the player pressed Esc
    try:
        await task
    except asyncio.CancelledError:
        print("cancelled:", task.cancelled())


asyncio.run(main())

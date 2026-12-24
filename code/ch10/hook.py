# Ch9's hook, once more: 30 Pokémon one at a time, with 30 threads, and with asyncio in ONE thread.
import asyncio
import threading
import time

from pokeapi_fake import aget_pokemon, get_pokemon

IDS = range(1, 31)


def one_at_a_time():
    return [get_pokemon(i) for i in IDS]


def thirty_threads():
    found = [None] * 30
    def fetch(i):
        found[i - 1] = get_pokemon(i)
    threads = [threading.Thread(target=fetch, args=(i,)) for i in IDS]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return found


async def one_thread_asyncio():
    return await asyncio.gather(*(aget_pokemon(i) for i in IDS))


def timed(label, fn):
    t0 = time.perf_counter()
    result = fn()
    print(f"{label:<22}{len(result)} Pokémon in {time.perf_counter() - t0:.2f} s")


timed("one at a time", one_at_a_time)
timed("30 threads (Ch9)", thirty_threads)
timed("asyncio, one thread", lambda: asyncio.run(one_thread_asyncio()))

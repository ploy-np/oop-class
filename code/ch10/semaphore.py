# A Semaphore keeps at most `limit` requests in flight: polite to the server, no 429s.
import asyncio
import time

from pokeapi_fake import aget_pokemon


class PoliteFetcher:
    def __init__(self, limit):
        self._sem = asyncio.Semaphore(limit)
        self.in_flight = self.peak = 0

    async def get(self, pokemon_id):
        async with self._sem:                # waits while `limit` run
            self.in_flight += 1
            self.peak = max(self.peak, self.in_flight)
            try:
                return await aget_pokemon(pokemon_id)
            finally:
                self.in_flight -= 1


async def main(limit):
    fetcher = PoliteFetcher(limit)
    t0 = time.perf_counter()
    await asyncio.gather(*(fetcher.get(i) for i in range(1, 31)))
    t = time.perf_counter() - t0
    print(f"limit {limit:>2}: peak {fetcher.peak:>2} in flight, {t:.2f} s")


for limit in (1, 5, 30):
    asyncio.run(main(limit))

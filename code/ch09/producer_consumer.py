# Producer/consumer: the main thread puts ids in a queue, 3 workers download, main saves.
import logging
import queue
import threading

from pokeapi_fake import get_pokemon

logging.basicConfig(
    level=logging.INFO,
    format="%(relativeCreated)4.0f ms  %(threadName)-10s %(message)s")
log = logging.getLogger("pokedex")
STOP = None                     # a "sentinel": no more work


def worker(jobs, results):
    while True:
        pokemon_id = jobs.get()     # waits for a job
        if pokemon_id is STOP:
            break
        pokemon = get_pokemon(pokemon_id)
        log.info("fetched #%d", pokemon_id)
        results.put(pokemon)


def main():
    jobs, results = queue.Queue(), queue.Queue()   # thread-safe
    workers = [threading.Thread(target=worker, args=(jobs, results),
                                name=f"worker-{i}") for i in (1, 2, 3)]
    for w in workers:
        w.start()
    for pokemon_id in range(1, 7):
        jobs.put(pokemon_id)
    for _ in workers:
        jobs.put(STOP)                # one STOP per worker
    for _ in range(6):
        pokemon = results.get()
        log.info("saved %s", pokemon["name"])
    for w in workers:
        w.join()
    log.info("all done")


if __name__ == "__main__":
    main()

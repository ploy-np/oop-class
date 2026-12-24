# A Thread is an object: subclass it and override run() (Ch5), or pass target= (composition).
import threading

from pokeapi_fake import get_pokemon


class Fetcher(threading.Thread):
    def __init__(self, pokemon_id):
        super().__init__(name=f"fetch-{pokemon_id}")
        self.pokemon_id = pokemon_id
        self.result = None           # set by run(); read after join()

    def run(self):                   # start() calls run() in the new thread
        self.result = get_pokemon(self.pokemon_id)["name"]


fetchers = [Fetcher(i) for i in (1, 4, 7)]
for f in fetchers:
    f.start()
for f in fetchers:
    f.join()
print([(f.name, f.result) for f in fetchers])

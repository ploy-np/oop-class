# An asyncio event loop in a worker thread. The game loop submits coroutines and polls the futures.
import asyncio
import threading


class AsyncWorker:
    def __init__(self):
        self._loop = asyncio.new_event_loop()
        thread = threading.Thread(target=self._loop.run_forever, daemon=True)
        thread.start()

    def submit(self, coro):
        """Start coro on the worker's loop; return a Future at once."""
        return asyncio.run_coroutine_threadsafe(coro, self._loop)

    def close(self):
        self._loop.call_soon_threadsafe(self._loop.stop)

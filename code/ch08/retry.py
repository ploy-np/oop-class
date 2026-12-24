# Retry with exponential backoff: try again, waiting 0.5 s, 1 s, 2 s ... but only when it may help.
import random

RETRY_STATUS = {429, 500, 502, 503, 504}          # too many requests, server trouble


def get_with_retry(get, url, *, tries=4, base=0.5, sleep=None):
    """Call get(url) until it gives a good response; return it.

    Retries on OSError (requests' errors are OSErrors) and on RETRY_STATUS.
    Waits base * 2**attempt seconds, plus jitter, or what Retry-After says.
    """
    import time
    sleep = sleep or time.sleep
    for attempt in range(tries):
        try:
            r = get(url)
        except OSError as e:
            if attempt == tries - 1:
                raise
            why = type(e).__name__
        else:
            if r.status_code not in RETRY_STATUS or attempt == tries - 1:
                return r              # OK, a 404, or the last try
            why = f"HTTP {r.status_code}"
            if "Retry-After" in r.headers:          # the server says when
                wait = float(r.headers["Retry-After"])
                print(f"  try {attempt + 1}: {why}, server says wait {wait:g} s")
                sleep(wait)
                continue
        wait = base * 2 ** attempt + random.uniform(0, 0.1)
        print(f"  try {attempt + 1}: {why}, waiting {wait:.2f} s")
        sleep(wait)


# ---- a fake server that fails twice, then works: no network, no real waiting
class Resp:
    def __init__(self, status, headers=None):
        self.status_code, self.headers = status, headers or {}


def flaky(script):
    answers = iter(script)

    def get(url):
        a = next(answers)
        if isinstance(a, Exception):
            raise a
        return a
    return get


if __name__ == "__main__":
    random.seed(1)
    waited = []
    nap = waited.append        # a fake sleep: no waiting

    def call(script):
        r = get_with_retry(flaky(script), "/pokemon/1", sleep=nap)
        print("final:", r.status_code)

    call([TimeoutError("slow"), Resp(503), Resp(200)])
    call([Resp(429, {"Retry-After": "3"}), Resp(200)])
    call([Resp(404)])                   # not retried
    print("total waiting:", round(sum(waited), 2), "s")

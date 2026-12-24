# Three ways a web call fails, and what requests does in each case.
import requests

URL = "https://pokeapi.co/api/v2/pokemon/"

# 1. The server answers, but with an error status. No exception yet!
r = requests.get(URL + "pikachuu", timeout=5)
print("1.", r.status_code, r.reason, "| r.ok =", r.ok)
try:
    r.raise_for_status()               # 4xx/5xx -> an exception
except requests.HTTPError as e:
    print("   HTTPError:", e)

# 2. The server is too slow for our timeout.
try:
    requests.get(URL + "pikachu", timeout=0.001)
except requests.Timeout as e:
    print("2.", type(e).__name__)

# 3. There is no server at all.
try:
    requests.get("https://no-such-host.invalid/", timeout=5)
except requests.ConnectionError as e:
    print("3.", type(e).__name__)

kinds = (requests.HTTPError, requests.Timeout, requests.ConnectionError)
print("all are RequestException:",
      all(issubclass(k, requests.RequestException) for k in kinds))

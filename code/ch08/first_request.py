# One GET request, and everything that came back. pip install requests
import requests

r = requests.get("https://pokeapi.co/api/v2/pokemon/pikachu", timeout=5)

print(r.request.method, r.request.url)          # what we sent
print(r.status_code, r.reason)                  # 200 OK
print(r.headers["Content-Type"])                # what the body is
data = r.json()                                 # JSON text -> dict
print(type(data).__name__, len(data), "keys:", list(data)[:4], "...")
print(data["name"], data["height"], data["weight"])
print([t["type"]["name"] for t in data["types"]])

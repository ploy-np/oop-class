# Pagination: a list endpoint sends one page at a time, plus a link to the next page.
import requests

url = "https://pokeapi.co/api/v2/pokemon"
params = {"limit": 4, "offset": 0}
for page in range(3):
    r = requests.get(url, params=params, timeout=5)
    r.raise_for_status()
    data = r.json()
    names = [p["name"] for p in data["results"]]
    print(f"page {page + 1} of {data['count']}: {names}")
    url, params = data["next"], None     # next has the query in it
    print("   next ->", url)

"""Records the real HTTP exchanges shown by the Ch8 request/response inspector.

    tools/.venv/bin/python tools/record_http.py  > code/ch08/recorded/exchanges.json

build_ch08.py runs this itself and keeps the last good result in code/ch08/recorded/,
so the slides still build offline. Bodies are trimmed to fit a slide; the trimming says so.
"""
import json
import sys
import time
from urllib.parse import urlsplit, parse_qsl

import requests

UA = "2147330-course-demo"
POKE = "https://pokeapi.co/api/v2"
METEO = "https://api.open-meteo.com/v1/forecast"
SHOW_HEADERS = ("content-type", "content-length", "cache-control", "retry-after", "x-ratelimit-limit",
                "x-ratelimit-remaining", "x-ratelimit-window")

PRESETS = [
    {"key": "one", "label": "GET one Pokémon", "method": "GET", "url": POKE + "/pokemon/pikachu",
     "keep": ["id", "name", "height", "weight", "types"],
     "note": "A <b>resource</b> by its name: <code>/pokemon/pikachu</code>. 200 OK, and the body is JSON: a dict of 21 keys, trimmed here."},
    {"key": "missing", "label": "GET a typo", "method": "GET", "url": POKE + "/pokemon/pikachuu",
     "note": "No such resource: <b>404 Not Found</b>. The server still answered; it is the request that was wrong (4xx = your fault)."},
    {"key": "page1", "label": "GET a list, page 1", "method": "GET", "url": POKE + "/pokemon", "params": {"limit": 3, "offset": 0},
     "note": "A collection. <b>Query parameters</b> after <code>?</code> choose the page; the body says how many there are and gives the <code>next</code> URL."},
    {"key": "page2", "label": "GET the next page", "method": "GET", "url": POKE + "/pokemon", "params": {"offset": 3, "limit": 3},
     "note": "Exactly the <code>next</code> URL from page 1. <code>previous</code> is no longer <code>null</code>."},
    {"key": "weather", "label": "GET weather (params)", "method": "GET", "url": METEO,
     "params": {"latitude": 13.74, "longitude": 100.53, "current": "temperature_2m,wind_speed_10m"},
     "keep": ["latitude", "longitude", "current_units", "current"],
     "note": "Another API, the same shape. Open-Meteo also sends its <b>rate limit</b> in headers: 600 calls a minute."},
    {"key": "bad", "label": "GET weather, latitude 200", "method": "GET", "url": METEO,
     "params": {"latitude": 200, "longitude": 100.53, "current": "temperature_2m"},
     "note": "<b>400 Bad Request</b>: the parameters are invalid. A good API explains why, in JSON."},
]


def trim(data, keep):
    if not isinstance(data, dict):
        return data
    if keep:
        out = {k: data[k] for k in keep}
        rest = len(data) - len(keep)
        if rest:
            out["…"] = f"{rest} more keys"
        return out
    return data


def flat(data):
    if isinstance(data, dict):
        return "{ " + ", ".join(json.dumps(k, ensure_ascii=False) + ": " + flat(v) for k, v in data.items()) + " }"
    if isinstance(data, list):
        return "[" + ", ".join(flat(v) for v in data) + "]"
    return json.dumps(data, ensure_ascii=False)


def pretty(data, ind=0, width=80):
    """JSON with small dicts and lists on one line, so a body fits a slide."""
    one = flat(data)
    if not isinstance(data, (dict, list)) or len(one) + ind <= width:
        return one
    pad = " " * (ind + 2)
    if isinstance(data, dict):
        items = [pad + json.dumps(k, ensure_ascii=False) + ": " + pretty(v, ind + 2, width) for k, v in data.items()]
        return "{\n" + ",\n".join(items) + "\n" + " " * ind + "}"
    items = [pad + pretty(v, ind + 2, width) for v in data]
    return "[\n" + ",\n".join(items) + "\n" + " " * ind + "]"


def record(p):
    t = time.perf_counter()
    r = requests.get(p["url"], params=p.get("params"), headers={"User-Agent": UA, "Accept": "application/json"}, timeout=10)
    ms = round((time.perf_counter() - t) * 1000)
    parts = urlsplit(r.request.url)
    try:
        body = pretty(trim(r.json(), p.get("keep")))
    except ValueError:
        body = r.text
    return {
        "key": p["key"], "label": p["label"], "note": p["note"], "method": r.request.method,
        "url": r.request.url, "host": parts.netloc, "path": parts.path, "query": parse_qsl(parts.query),
        "reqHeaders": [["Host", parts.netloc], ["User-Agent", UA], ["Accept", "application/json"]],
        "status": r.status_code, "reason": r.reason, "ms": ms,
        "resHeaders": [["-".join(w.capitalize() for w in k.split("-")).replace("Ratelimit", "RateLimit"), v] for k, v in r.headers.items() if k.lower() in SHOW_HEADERS],
        "body": body,
    }


if __name__ == "__main__":
    json.dump({"recorded": time.strftime("%Y-%m-%d"), "exchanges": [record(p) for p in PRESETS]},
              sys.stdout, ensure_ascii=False, indent=1)

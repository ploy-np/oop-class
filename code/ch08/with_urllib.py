# Case study, version 1: the standard library's urllib (no pip install needed).
import json
import urllib.error
import urllib.parse
import urllib.request

URL = "https://api.open-meteo.com/v1/forecast"


def temperature(lat, lon):
    params = {"latitude": lat, "longitude": lon, "current": "temperature_2m"}
    query = urllib.parse.urlencode(params)
    req = urllib.request.Request(URL + "?" + query)
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:      # 4xx/5xx arrive as exceptions
        if e.code == 400:
            reason = json.loads(e.read().decode("utf-8"))["reason"]
            raise ValueError(reason) from None
        raise
    return data["current"]["temperature_2m"]


print("Bangkok:", temperature(13.74, 100.53), "°C")
try:
    temperature(200, 100.53)
except ValueError as e:
    print("ValueError:", e)

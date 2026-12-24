# Case study, version 2: the same function with requests.
import requests

URL = "https://api.open-meteo.com/v1/forecast"


def temperature(lat, lon):
    params = {"latitude": lat, "longitude": lon, "current": "temperature_2m"}
    r = requests.get(URL, params=params, timeout=5)
    if r.status_code == 400:                 # just a status here
        raise ValueError(r.json()["reason"])
    r.raise_for_status()
    return r.json()["current"]["temperature_2m"]


print("Bangkok:", temperature(13.74, 100.53), "°C")
try:
    temperature(200, 100.53)
except ValueError as e:
    print("ValueError:", e)

# Query parameters: let requests build the URL. Open-Meteo needs no key.
import requests

params = {
    "latitude": 13.74, "longitude": 100.53,     # Bangkok
    "current": "temperature_2m,wind_speed_10m",
    "timezone": "Asia/Bangkok",
}
URL = "https://api.open-meteo.com/v1/forecast"
r = requests.get(URL, params=params, timeout=5)
r.raise_for_status()
print(r.url)
now = r.json()["current"]
t, wind = now["temperature_2m"], now["wind_speed_10m"]
print(now["time"], t, "°C", wind, "km/h")
print({k: v for k, v in r.headers.items() if "RateLimit" in k})

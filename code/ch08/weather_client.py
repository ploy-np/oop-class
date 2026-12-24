# The same Adapter idea for Open-Meteo: your game asks for Weather, not for JSON.
from dataclasses import dataclass

CODES = {0: "clear", 1: "mostly clear", 2: "partly cloudy", 3: "cloudy", 45: "fog",
         61: "light rain", 63: "rain", 65: "heavy rain", 80: "showers", 95: "thunderstorm"}


@dataclass(frozen=True)
class Weather:
    temp_c: float
    wind_kmh: float
    description: str

    @property
    def is_rainy(self):
        return any(w in self.description for w in ("rain", "showers", "thunder"))


class WeatherClient:
    URL = "https://api.open-meteo.com/v1/forecast"

    def __init__(self, session=None, *, timeout=5.0):
        if session is None:
            import requests
            session = requests.Session()
        self._session, self._timeout = session, timeout

    def now(self, lat, lon):
        params = {"latitude": lat, "longitude": lon,
                  "current": "temperature_2m,wind_speed_10m,weather_code"}
        r = self._session.get(self.URL, params=params, timeout=self._timeout)
        r.raise_for_status()
        c = r.json()["current"]
        return Weather(c["temperature_2m"], c["wind_speed_10m"],
                       CODES.get(c["weather_code"], f"code {c['weather_code']}"))


if __name__ == "__main__":
    w = WeatherClient().now(13.74, 100.53)
    print(w, "| rainy:", w.is_rainy)

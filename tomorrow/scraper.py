import json
import os
from datetime import datetime, timezone
import time
import requests


BASE_URL = "https://api.tomorrow.io/v4"
FIELDS = [
    "temperature",
    "windSpeed",
    "humidity",
    "precipitationProbability",
    "precipitationIntensity",
]
TIMESTEP = "1h"


class Scraper:

    def fetch(self, lat: str, lon: str, start_iso: str, end_iso: str) -> dict:
        url = f"{BASE_URL}/timelines"
        params = {
            "location": f"{lat},{lon}",
            "fields": ",".join(FIELDS),
            "timesteps": TIMESTEP,
            "startTime": start_iso,
            "endTime": end_iso,
            "units": "metric",
            "apikey": os.getenv("TOMORROW_API_KEY"),
        }
        r = requests.get(url, params=params, timeout=30)
        r.raise_for_status()
        return r.json()

    def parse(self, location_id: str, raw_data: dict) -> list:
        now = datetime.now(timezone.utc)
        rows = []
        data = raw_data.get("data", {})
        timelines = []
        for t in data.get("timelines", []):
            timelines.append(t)
        for tl in timelines:
            for it in tl.get("intervals", []):
                ts = datetime.fromisoformat(it["startTime"].replace("Z", "+00:00"))
                values = it.get("values", {})
                is_forecast = ts > now
                rows.append(
                    {
                        "location_id": location_id,
                        "ts": ts,
                        "retrieved_at": now,
                        "is_forecast": is_forecast,
                        "temperature_c": values.get("temperature"),
                        "wind_speed_m_s": values.get("windSpeed"),
                        "humidity_percent": values.get("humidity"),
                        "precip_mm": values.get("precipitationIntensity"),
                        "raw_json": json.dumps(it),
                    }
                )
        return rows

    def run(self, locations: list, start_iso: str, end_iso: str):
        all_data = []
        for loc in locations:
            raw_json = self.fetch(loc["lat"], loc["lon"], start_iso, end_iso)
            parsed_data = self.parse(loc["id"], raw_json)
            all_data.extend(parsed_data)
            time.sleep(3)
        return all_data

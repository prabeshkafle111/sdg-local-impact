import json
from datetime import datetime
from zoneinfo import ZoneInfo
import requests

API_URL = "https://api.open-meteo.com/v1/forecast"
TIMEZONE = "Asia/Kathmandu"
PAST_DAYS = 15      
FORECAST_DAYS = 8   
CITIES = [
    {"city": "Kathmandu", "lat": 27.7172, "lon": 85.324},
    {"city": "Bhaktapur", "lat": 27.671, "lon": 85.4298},
    {"city": "Lalitpur", "lat": 27.6588, "lon": 85.3247},
]

WMO_MAP = {
    0: ("Clear sky", "☀️"),
    1: ("Mostly clear", "🌤️"),
    2: ("Partly cloudy", "⛅"),
    3: ("Overcast", "☁️"),
    45: ("Fog", "🌫️"),
    48: ("Depositing rime fog", "🌫️"),
    51: ("Light drizzle", "🌦️"),
    53: ("Drizzle", "🌦️"),
    55: ("Dense drizzle", "🌧️"),
    56: ("Light freezing drizzle", "🌧️"),
    57: ("Freezing drizzle", "🌧️"),
    61: ("Light rain", "🌧️"),
    63: ("Moderate rain", "🌧️"),
    65: ("Heavy rain", "🌧️"),
    66: ("Light freezing rain", "🌧️"),
    67: ("Heavy freezing rain", "🌧️"),
    71: ("Light snow", "🌨️"),
    73: ("Moderate snow", "🌨️"),
    75: ("Heavy snow", "❄️"),
    77: ("Snow grains", "🌨️"),
    80: ("Light rain showers", "🌦️"),
    81: ("Rain showers", "🌧️"),
    82: ("Heavy rain showers", "🌧️"),
    85: ("Light snow showers", "🌨️"),
    86: ("Heavy snow showers", "❄️"),
    95: ("Thunderstorm", "⛈️"),
    96: ("Thunderstorm with hail", "⛈️"),
    99: ("Severe thunderstorm", "⛈️"),
}


def fetch_city_records(city_info: dict, today_str: str) -> list[dict]:
    params = {
        "latitude": city_info["lat"],
        "longitude": city_info["lon"],
        "timezone": TIMEZONE,
        "past_days": PAST_DAYS,
        "forecast_days": FORECAST_DAYS,
        "daily": ",".join([
            "weather_code",
            "temperature_2m_max",
            "temperature_2m_min",
            "relative_humidity_2m_mean",
            "wind_speed_10m_max",
            "precipitation_sum",
            "precipitation_probability_max",
        ]),
    }

    response = requests.get(API_URL, params=params, timeout=15)
    response.raise_for_status()
    daily = response.json()["daily"]

    records = []
    slug = city_info["city"].lower().replace(" ", "-")

    for i, date_str in enumerate(daily["time"]):
        code = daily["weather_code"][i]
        condition, icon = WMO_MAP.get(code, ("Unknown", "🌡️"))

        # Keep rainChance as null for past dates, matching your sample format
        raw_rain_chance = daily["precipitation_probability_max"][i]
        rain_chance = (
            int(round(raw_rain_chance))
            if date_str >= today_str and raw_rain_chance is not None
            else None
        )

        humidity = daily["relative_humidity_2m_mean"][i]
        temp_max = daily["temperature_2m_max"][i]
        temp_min = daily["temperature_2m_min"][i]
        wind_max = daily["wind_speed_10m_max"][i]
        rain_mm = daily["precipitation_sum"][i]

        records.append({
            "id": f"{slug}-{date_str}",
            "city": city_info["city"],
            "lat": city_info["lat"],
            "lon": city_info["lon"],
            "date": date_str,
            "tempMax": round(float(temp_max), 1) if temp_max is not None else None,
            "tempMin": round(float(temp_min), 1) if temp_min is not None else None,
            "humidity": int(round(humidity)) if humidity is not None else None,
            "windMax": round(float(wind_max), 1) if wind_max is not None else None,
            "rainChance": rain_chance,
            "rainMm": round(float(rain_mm), 1) if rain_mm is not None else 0.0,
            "condition": condition,
            "icon": icon,
        })

    return records


def main() -> None:
    today_str = datetime.now(ZoneInfo(TIMEZONE)).strftime("%Y-%m-%d")
    all_records = []

    for city in CITIES:
        print(f"Fetching weather data for {city['city']}...")
        all_records.extend(fetch_city_records(city, today_str))

    output = {"records": all_records}
    output_file = "data.json"

   
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(all_records)} real weather records to {output_file}.")


if __name__ == "__main__":
    main()
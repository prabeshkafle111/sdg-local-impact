# Data Source Documentation — ClimateTracker

This document describes where the climate and weather data in `data.json` comes from, how it is extracted using `fetch_climate.py`, and how it is structured for the ClimateTracker web application.

---

## 1. Upstream Data Provider

- **Provider:** [Open-Meteo API](https://open-meteo.com/)
- **Endpoint:** `https://api.open-meteo.com/v1/forecast`
- **Access:** Free, no API key required
- **Timezone:** `Asia/Kathmandu` (UTC+05:45)
- **Last Generated (in current `data.json`):** `2026-12-18T08:08:39Z`
- **Date Range Covered:** `2026-12-03` to `2026-12-25` (23 days per city, 69 total records)

---

## 2. Locations Covered

The script fetches daily weather data for three cities in the Kathmandu Valley, Nepal:

| City | Latitude | Longitude |
| :--- | :--- | :--- |
| Kathmandu | `27.7172` | `85.324` |
| Bhaktapur | `27.671` | `85.4298` |
| Lalitpur | `27.6588` | `85.3247` |

---

## 3. Data Extraction (`fetch_climate.py`)

`fetch_climate.py` uses Python's standard library (`json`, `urllib.parse`, `urllib.request`, `datetime`) to query the Open-Meteo API for each city and save the combined output to `data.json`.

### How to Run
- **Requirements:** Python 3.8+ and an active internet connection (no external packages needed).
- **Command:**
  ```bash
  python fetch_climate.py
  ```
- **Updating the Date Range:** Modify `START_DATE` and `END_DATE` at the top of `fetch_climate.py` (in `YYYY-MM-DD` format) before running the script.

### API Parameters Requested
The following daily variables are requested via the `daily` query parameter:
- `weather_code` — WMO weather interpretation code
- `temperature_2m_max` — Daily maximum air temperature at 2m ($^\circ\text{C}$)
- `temperature_2m_min` — Daily minimum air temperature at 2m ($^\circ\text{C}$)
- `relative_humidity_2m_mean` — Daily mean relative humidity (%)
- `wind_speed_10m_max` — Daily maximum wind speed at 10m ($\text{km/h}$)
- `precipitation_sum` — Total daily precipitation ($\text{mm}$)
- `precipitation_probability_max` — Maximum daily precipitation probability (%) *(may be `null` for past days)*

---

## 4. Data Transformation & `data.json` Schema

During extraction, `fetch_climate.py`:
1. Generates a unique record `id` in the format `<city>-<date>` (e.g., `kathmandu-2026-12-03`).
2. Rounds `relative_humidity_2m_mean` to the nearest whole number (or `null` if unavailable).
3. Maps the numeric WMO `weather_code` to a human-readable `condition` string and an emoji `icon`:

| WMO Code | Condition | Icon |
| :--- | :--- | :--- |
| `0` | Clear sky | ☀️ |
| `1` | Mostly clear | 🌤️ |
| `2` | Partly cloudy | ⛅ |
| `3` | Overcast | ☁️ |
| `45`, `48` | Fog | 🌫️ |
| `51` | Light drizzle | 🌦️ |
| `53` | Drizzle | 🌦️ |
| `55` | Heavy drizzle | 🌦️ |
| `61` | Light rain | 🌧️ |
| `63` | Rain | 🌧️ |
| `65` | Heavy rain | 🌧️ |
| `71` | Light snow | 🌨️ |
| `73` | Snow | 🌨️ |
| `75` | Heavy snow | ❄️ |
| `80`, `81` | Rain showers | 🌦️ |
| `82` | Heavy showers | ⛈️ |
| `95`, `96`, `99` | Thunderstorm | ⛈️ |

### Output Format
```json
{
  "generated": "2026-12-18T08:08:39Z",
  "source": "Open-Meteo API (https://open-meteo.com) - daily data, timezone Asia/Kathmandu",
  "records": [
    {
      "id": "kathmandu-2026-12-03",
      "city": "Kathmandu",
      "lat": 27.7172,
      "lon": 85.324,
      "date": "2026-12-03",
      "tempMax": 21.0,
      "tempMin": 9.1,
      "humidity": 74,
      "windMax": 7.4,
      "rainChance": 0,
      "rainMm": 0.0,
      "condition": "Overcast",
      "icon": "☁️"
    }
  ]
}
```
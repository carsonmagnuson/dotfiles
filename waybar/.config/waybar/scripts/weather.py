#!/usr/bin/env python3
"""Weather for waybar (Open-Meteo, no API key). Prints waybar JSON.

Location is private (not in the public repo): ~/.local/share/weather/location holds one line,
"LAT LON Place name", e.g. "40.71 -74.01 New York". `weather.py --open` opens the forecast page.
"""
import json, os, sys, time, urllib.request
LOCATION = os.path.expanduser(os.environ.get("WEATHER_LOCATION", "~/.local/share/weather/location"))
CACHE = os.path.expanduser("~/.cache/waybar-weather.json")


def location():
    try:
        lat, lon, *place = open(LOCATION).read().split()
        return float(lat), float(lon), " ".join(place)
    except (OSError, ValueError):
        return None


LOC = location()
if LOC is None:
    print(json.dumps({"text": "\U000F0590 ?", "class": "error",
                      "tooltip": f"no location: put \"LAT LON Place\" in {LOCATION}"}))
    sys.exit()
LAT, LON, PLACE = LOC
if sys.argv[1:] == ["--open"]:
    import subprocess
    subprocess.Popen(["xdg-open", f"https://forecast.weather.gov/MapClick.php?lat={LAT}&lon={LON}"])
    sys.exit()
URL = ("https://api.open-meteo.com/v1/forecast?latitude=%s&longitude=%s"
       "&current=temperature_2m,apparent_temperature,weather_code,is_day,wind_speed_10m,relative_humidity_2m"
       "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,sunrise,sunset"
       "&temperature_unit=fahrenheit&wind_speed_unit=mph&timezone=auto&forecast_days=3") % (LAT, LON)

# WMO weather code -> (day icon, night icon, description)
SUN, MOON, PART, NPART, CLOUD = "\U000F0599", "\U000F0594", "\U000F0595", "\U000F0F31", "\U000F0590"
FOG, RAIN, POUR, SNOW, STORM, DRIZ = "\U000F0591", "\U000F0597", "\U000F0596", "\U000F0598", "\U000F0593", "\U000F0597"
def describe(code):
    if code == 0: return SUN, MOON, "Clear"
    if code in (1, 2): return PART, NPART, "Partly cloudy" if code == 2 else "Mostly clear"
    if code == 3: return CLOUD, CLOUD, "Overcast"
    if code in (45, 48): return FOG, FOG, "Fog"
    if 51 <= code <= 57: return DRIZ, DRIZ, "Drizzle"
    if code in (61, 63, 80, 81): return RAIN, RAIN, "Rain"
    if code in (65, 82): return POUR, POUR, "Heavy rain"
    if code in (66, 67): return RAIN, RAIN, "Freezing rain"
    if 71 <= code <= 77 or code in (85, 86): return SNOW, SNOW, "Snow"
    if code >= 95: return STORM, STORM, "Thunderstorm"
    return CLOUD, CLOUD, "?"

def fetch():
    try:
        with urllib.request.urlopen(URL, timeout=8) as r: data = json.load(r)
        data["place"] = PLACE                        # for the lock screen
        with open(CACHE, "w") as f: json.dump(data, f)
        return data, False
    except Exception:
        try:
            with open(CACHE) as f: return json.load(f), True
        except Exception: return None, True

data, stale = fetch()
if not data:
    print(json.dumps({"text": "\U000F0590 --", "tooltip": "weather unavailable", "class": "error"})); sys.exit()

c, d = data["current"], data["daily"]
day_i, night_i, desc = describe(c["weather_code"])
icon = day_i if c["is_day"] else night_i
temp = round(c["temperature_2m"])
lines = [f"<b>{PLACE}</b>  {desc}",
         f"{temp}°F, feels {round(c['apparent_temperature'])}°F",
         f"wind {round(c['wind_speed_10m'])} mph · humidity {c['relative_humidity_2m']}%",
         f"sunrise {d['sunrise'][0][-5:]} · sunset {d['sunset'][0][-5:]}", ""]
for i, date in enumerate(d["time"]):
    di, _, dd = describe(d["weather_code"][i])
    name = "Today" if i == 0 else time.strftime("%a", time.strptime(date, "%Y-%m-%d"))
    lines.append(f"<tt>{name:<5}</tt> {di}  {round(d['temperature_2m_min'][i])}–{round(d['temperature_2m_max'][i])}°F  "
                 f"{d['precipitation_probability_max'][i]}% rain  <i>{dd}</i>")
if stale: lines.append("\n<i>offline: showing last update</i>")
cls = "cold" if temp <= 32 else "hot" if temp >= 85 else "rain" if desc in ("Rain", "Heavy rain", "Drizzle", "Thunderstorm") else "normal"
print(json.dumps({"text": f"{icon} {temp}°F", "tooltip": "\n".join(lines), "class": cls}))

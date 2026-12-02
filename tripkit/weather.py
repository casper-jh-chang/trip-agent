"""`trip weather`: weather for the trip dates without inventing a forecast (R-T7).

Dates within FORECAST_DAYS of today use the Open-Meteo forecast; later dates use the average of the same calendar
window over the past CLIMATE_YEARS years (Open-Meteo archive) and are labelled as an average. Free, no API key.
"""
import datetime as dt
import json
import time
import urllib.parse
import urllib.request

from .trip import Trip, render_bbox

FORECAST_DAYS = 7
CLIMATE_YEARS = 10
WINDOW_DAYS = 3
RAIN_MM = 1.0
UA = {"User-Agent": "trip-agent (open-source trip planner)"}
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
WEATHER_CODES = {0: "晴", 1: "晴间多云", 2: "多云", 3: "阴", 45: "雾", 48: "雾", 51: "小毛毛雨", 53: "毛毛雨", 55: "毛毛雨",
                 61: "小雨", 63: "中雨", 65: "大雨", 71: "小雪", 73: "中雪", 75: "大雪", 80: "阵雨", 81: "阵雨", 82: "强阵雨",
                 95: "雷阵雨", 96: "雷阵雨", 99: "雷阵雨"}


def _get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)


def _url(base, **params):
    return base + "?" + "&".join(f"{k}={urllib.parse.quote(str(v), safe=',/')}" for k, v in params.items())


def _place(trip):
    itin = trip.load("itinerary.json", default={})
    if isinstance(itin.get("center"), list) and len(itin["center"]) == 2:
        return itin["center"]
    if itin.get("days") or (itin.get("map") or {}).get("bbox"):
        W, S, E, N = render_bbox(itin)
        return [round((W + E) / 2, 4), round((S + N) / 2, 4)]
    raise SystemExit("weather needs a location: set itinerary.center [lon, lat] or add geocoded pins first")


def _dates(prefs):
    d = prefs.get("dates") or {}
    try:
        a, b = dt.date.fromisoformat(d["start"]), dt.date.fromisoformat(d["end"])
    except (KeyError, TypeError, ValueError):
        raise SystemExit("weather needs preferences.dates.start and .end (YYYY-MM-DD)")
    return [a + dt.timedelta(n) for n in range((b - a).days + 1)]


def _forecast(lon, lat, tz, dates):
    data = _get_json(_url(FORECAST_URL, latitude=lat, longitude=lon, timezone=tz, start_date=dates[0], end_date=dates[-1],
                          daily="temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code"))["daily"]
    rows = {}
    for i, day in enumerate(data["time"]):
        code = data["weather_code"][i]
        rows[day] = {"date": day, "source": "forecast", "tmax": data["temperature_2m_max"][i], "tmin": data["temperature_2m_min"][i],
                     "rain_chance": data["precipitation_probability_max"][i], "sky": WEATHER_CODES.get(code, f"天气代码 {code}")}
    return [rows[d.isoformat()] for d in dates if d.isoformat() in rows]


def _climate(lon, lat, tz, dates):
    first, last = dates[0] - dt.timedelta(WINDOW_DAYS), dates[-1] + dt.timedelta(WINDOW_DAYS)
    start = first.replace(year=first.year - CLIMATE_YEARS)
    end = last.replace(year=last.year - 1)
    data = _get_json(_url(ARCHIVE_URL, latitude=lat, longitude=lon, timezone=tz, start_date=start, end_date=end,
                          daily="temperature_2m_max,temperature_2m_min,precipitation_sum"))["daily"]
    obs = [(dt.date.fromisoformat(day), data["temperature_2m_max"][i], data["temperature_2m_min"][i], data["precipitation_sum"][i])
           for i, day in enumerate(data["time"])]
    out = []
    for d in dates:
        near = []
        for day, hi, lo, rain in obs:
            if None in (hi, lo, rain):
                continue
            same = dt.date(day.year, d.month, min(d.day, 28) if (d.month, d.day) == (2, 29) else d.day)
            if abs((day - same).days) <= WINDOW_DAYS or abs((day - same.replace(year=same.year + 1)).days) <= WINDOW_DAYS \
                    or abs((day - same.replace(year=same.year - 1)).days) <= WINDOW_DAYS:
                near.append((hi, lo, rain))
        if not near:
            continue
        out.append({"date": d.isoformat(), "source": "climate", "years": CLIMATE_YEARS,
                    "tmax": round(sum(x[0] for x in near) / len(near), 1), "tmin": round(sum(x[1] for x in near) / len(near), 1),
                    "rain_days_share": round(sum(x[2] >= RAIN_MM for x in near) / len(near), 2)})
    return out


def build(trip: Trip, today=None):
    """Write weather.json for the trip dates and return it."""
    today = today or dt.date.today()
    prefs = trip.load("preferences.json", default={})
    dates = _dates(prefs)
    lon, lat = _place(trip)
    tz = prefs.get("tz") or "auto"
    near = [d for d in dates if 0 <= (d - today).days <= FORECAST_DAYS]
    far = [d for d in dates if d not in near]
    days = (_forecast(lon, lat, tz, near) if near else []) + (_climate(lon, lat, tz, far) if far else [])
    days.sort(key=lambda r: r["date"])
    sources = {r["source"] for r in days}
    w = {"queried": today.isoformat(), "location": [lon, lat], "source": sources.pop() if len(sources) == 1 else "mixed", "days": days}
    trip.save("weather.json", w)
    return w


def markdown(w):
    """The 天气 section for roadbook.md."""
    lines = ["| 日期 | 最高 / 最低 | 降水 | 说明 |", "|---|---|---|---|"]
    for r in w["days"]:
        if r["source"] == "forecast":
            lines.append(f"| {r['date']} | {r['tmax']:.0f}° / {r['tmin']:.0f}° | 降水概率 {r['rain_chance']}% | 预报：{r['sky']} |")
        else:
            lines.append(f"| {r['date']} | {r['tmax']:.0f}° / {r['tmin']:.0f}° | 近 {r['years']} 年同期约 {r['rain_days_share']:.0%} 的日子有降水（雨或雪） | 历史同期均值 |")
    notes = []
    if any(r["source"] == "climate" for r in w["days"]):
        notes.append(f"标「历史同期均值」的日子离出发还超过 {FORECAST_DAYS} 天，没有可靠的预报：数字是过去 {CLIMATE_YEARS} 年同一时段的平均，不是预报。出发前一周再运行一次 `trip weather` 换成预报。")
    if any(r["source"] == "forecast" for r in w["days"]):
        notes.append("预报来自 Open-Meteo，越往后越不准，出发前一天再看一次。")
    return "\n".join(lines + [""] + [f"> {n}" for n in notes] + [f"> 数据来源：Open-Meteo（{w['queried']} 查询）"]) + "\n"

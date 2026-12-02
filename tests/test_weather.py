"""Guards against TripStar's invented weather: it wrote "sunny, 25°C" for five December days 24 days out, a range no
forecast covers. Within 7 days of departure we use the forecast; further out we use the historical average for the
same dates and label it as an average, never as a forecast (R-T7). No network here: the HTTP fetch is stubbed.
"""
import datetime as dt

import pytest

from conftest import JINAN, load, save
from tripkit import weather
from tripkit.trip import Trip


def archive_payload(start, end, tmax=8.0, tmin=-2.0, rain_every=4):
    d0, d1 = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
    days = [(d0 + dt.timedelta(n)).isoformat() for n in range((d1 - d0).days + 1)]
    return {"daily": {"time": days, "temperature_2m_max": [tmax] * len(days), "temperature_2m_min": [tmin] * len(days),
                      "precipitation_sum": [2.0 if i % rain_every == 0 else 0.0 for i in range(len(days))]}}


def forecast_payload(dates):
    return {"daily": {"time": dates, "temperature_2m_max": [10.0] * len(dates), "temperature_2m_min": [1.0] * len(dates),
                      "precipitation_probability_max": [20] * len(dates), "weather_code": [3] * len(dates)}}


def test_far_trip_uses_climate_average_and_says_so(copy_trip, monkeypatch):
    t = copy_trip(JINAN)
    urls = []
    def fake(url):
        urls.append(url)
        q = dict(p.split("=") for p in url.split("?")[1].split("&"))
        return archive_payload(q["start_date"], q["end_date"])
    monkeypatch.setattr(weather, "_get_json", fake)
    w = weather.build(Trip(t), today=dt.date(2026, 12, 1))
    assert w["source"] == "climate" and all("archive-api" in u for u in urls)
    assert [d["date"] for d in w["days"]] == ["2026-12-22", "2026-12-23", "2026-12-24", "2026-12-25"]
    d = w["days"][0]
    assert d["tmax"] == 8.0 and d["tmin"] == -2.0 and 0 < d["rain_days_share"] < 1
    md = weather.markdown(w)
    assert "历史同期均值" in md and "不是预报" in md
    assert load(t, "weather.json")["source"] == "climate"


def test_near_trip_uses_the_forecast(copy_trip, monkeypatch):
    t = copy_trip(JINAN)
    monkeypatch.setattr(weather, "_get_json", lambda url: forecast_payload(["2026-12-22", "2026-12-23", "2026-12-24", "2026-12-25"]))
    w = weather.build(Trip(t), today=dt.date(2026, 12, 19))
    assert w["source"] == "forecast"
    assert w["days"][0]["rain_chance"] == 20 and "预报" in weather.markdown(w)


def test_trip_partly_inside_the_forecast_window_uses_climate_for_the_rest(copy_trip, monkeypatch):
    t = copy_trip(JINAN)
    def fake(url):
        if "archive-api" in url:
            q = dict(p.split("=") for p in url.split("?")[1].split("&"))
            return archive_payload(q["start_date"], q["end_date"])
        return forecast_payload(["2026-12-22", "2026-12-23"])
    monkeypatch.setattr(weather, "_get_json", fake)
    w = weather.build(Trip(t), today=dt.date(2026, 12, 16))
    assert [d["source"] for d in w["days"]] == ["forecast", "forecast", "climate", "climate"]


def test_trip_without_dates_or_location_stops_with_a_reason(copy_trip):
    t = copy_trip(JINAN)
    p = load(t, "preferences.json"); p["dates"] = {}; save(t, "preferences.json", p)
    with pytest.raises(SystemExit) as e:
        weather.build(Trip(t), today=dt.date(2026, 12, 1))
    assert "dates" in str(e.value)


# interrogate findings (2026-12-02)
def climate_stub(urls=None):
    def fake(url):
        if urls is not None:
            urls.append(url)
        q = dict(p.split("=") for p in url.split("?")[1].split("&"))
        return archive_payload(q["start_date"], q["end_date"])
    return fake


@pytest.mark.parametrize("start,end", [("2028-03-03", "2028-03-04"), ("2028-02-25", "2028-02-26"), ("2028-02-28", "2028-03-01")])
def test_leap_day_windows_do_not_crash(copy_trip, monkeypatch, start, end):
    t = copy_trip(JINAN)
    p = load(t, "preferences.json"); p["dates"] = {"start": start, "end": end}; save(t, "preferences.json", p)
    monkeypatch.setattr(weather, "_get_json", climate_stub())
    w = weather.build(Trip(t), today=dt.date(2026, 12, 2))
    assert len(w["days"]) == len(weather._dates(p))


def test_archive_never_asks_for_the_future(copy_trip, monkeypatch):
    t = copy_trip(JINAN)
    p = load(t, "preferences.json"); p["dates"] = {"start": "2028-02-28", "end": "2028-03-01"}; save(t, "preferences.json", p)
    urls = []
    monkeypatch.setattr(weather, "_get_json", climate_stub(urls))
    w = weather.build(Trip(t), today=dt.date(2026, 12, 2))
    end = dict(x.split("=") for x in urls[0].split("?")[1].split("&"))["end_date"]
    assert end < "2026-12-02"
    assert all(d["years"] <= weather.CLIMATE_YEARS for d in w["days"])


def test_null_forecast_values_do_not_crash_markdown():
    w = {"queried": "2026-12-02", "days": [{"date": "2026-12-03", "source": "forecast", "tmax": None, "tmin": None, "rain_chance": None, "sky": "阴"}]}
    md = weather.markdown(w)
    assert "None" not in md


def test_past_dates_are_not_described_as_before_departure(copy_trip, monkeypatch):
    t = copy_trip(JINAN)
    p = load(t, "preferences.json"); p["dates"] = {"start": "2026-11-01", "end": "2026-11-02"}; save(t, "preferences.json", p)
    monkeypatch.setattr(weather, "_get_json", climate_stub())
    md = weather.markdown(weather.build(Trip(t), today=dt.date(2026, 12, 2)))
    assert "离出发还超过" not in md and "已经过去" in md

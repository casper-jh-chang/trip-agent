"""Guards against Jinan's cross-city geocodes (R-D16): Nominatim put 广源居 in Hefei and 亮亮面馆 in
Cangzhou, and the coordinates went straight into the itinerary. A geocode result must lie inside the
trip's map bbox and within 50 km of the other pins; otherwise it is rejected and the candidates printed.
"""
from conftest import JINAN, load, save
from tripkit import misc
from tripkit.trip import Trip

HEFEI = {"lon": 117.283, "lat": 31.861, "name": "广源居, 合肥市, 安徽省", "type": "restaurant"}
CANGZHOU = {"lon": 116.857, "lat": 38.304, "name": "亮亮面馆, 沧州市, 河北省", "type": "restaurant"}
JINAN_SHOP = {"lon": 117.0201, "lat": 36.6692, "name": "广源居鲁菜馆, 济南市", "type": "restaurant"}
JINAN_ROAD = {"lon": 117.0045, "lat": 36.6479, "name": "经七路, 济南市", "type": "residential"}


def clear(t, day, n):
    it = load(t, "itinerary.json")
    p = it["days"][day - 1]["pins"][n - 1]
    p.pop("lon"); p.pop("lat")
    save(t, "itinerary.json", it)


def pin(t, day, n):
    return load(t, "itinerary.json")["days"][day - 1]["pins"][n - 1]


def test_cross_city_result_is_rejected(copy_trip, monkeypatch, capsys):
    t = copy_trip(JINAN); clear(t, 1, 7)
    monkeypatch.setattr(misc, "geocode", lambda q, viewbox=None: [HEFEI])
    misc.geocode_missing(Trip(t))
    assert "lon" not in pin(t, 1, 7)
    out = capsys.readouterr().out
    assert "rejected" in out and "合肥" in out


def test_first_acceptable_candidate_wins(copy_trip, monkeypatch):
    t = copy_trip(JINAN); clear(t, 1, 7)
    monkeypatch.setattr(misc, "geocode", lambda q, viewbox=None: [CANGZHOU, JINAN_SHOP])
    misc.geocode_missing(Trip(t))
    p = pin(t, 1, 7)
    assert (p["lon"], p["lat"]) == (117.0201, 36.6692) and "济南" in p["geo_src"]


def test_street_level_result_is_marked(copy_trip, monkeypatch):
    t = copy_trip(JINAN); clear(t, 2, 2)
    monkeypatch.setattr(misc, "geocode", lambda q, viewbox=None: [JINAN_ROAD])
    misc.geocode_missing(Trip(t))
    assert "街道级" in pin(t, 2, 2)["geo_src"]


def test_far_but_inside_bbox_result_is_rejected_by_distance(copy_trip, monkeypatch):
    t = copy_trip(JINAN)
    it = load(t, "itinerary.json"); it["map"]["bbox"] = [110, 30, 125, 40]; save(t, "itinerary.json", it)
    clear(t, 1, 7)
    monkeypatch.setattr(misc, "geocode", lambda q, viewbox=None: [CANGZHOU])
    misc.geocode_missing(Trip(t))
    assert "lon" not in pin(t, 1, 7)


def test_pin_with_half_a_coordinate_does_not_crash(copy_trip, monkeypatch):
    t = copy_trip(JINAN)
    it = load(t, "itinerary.json"); it["days"][0]["pins"][1]["lat"] = None; save(t, "itinerary.json", it)
    clear(t, 1, 3)
    monkeypatch.setattr(misc, "geocode", lambda q, viewbox=None: [JINAN_SHOP])
    misc.geocode_missing(Trip(t))


def test_no_unbounded_retry_when_the_map_bbox_is_known(copy_trip, monkeypatch):
    t = copy_trip(JINAN); clear(t, 1, 7)
    calls = []
    monkeypatch.setattr(misc, "geocode", lambda q, viewbox=None: calls.append(viewbox) or [])
    misc.geocode_missing(Trip(t))
    assert calls == [load(t, "itinerary.json")["map"]["bbox"]]

"""Map extents and the shared projection.

Guards against: pins, routes and raster layers drifting apart on the page. Every layer is
drawn in one "world pixel" space, so lon/lat -> world px must be exact and reversible, and
the fetch/render extents must be derived the same way in every step.
(The Jinan run's 0.3 km route came from a fetch extent that missed two pins; the assertion
for that lives with T1 in M4. Here we pin down the helpers it will rely on.)
"""
import pytest

from conftest import JINAN, load
from tripkit.geo import Proj, utm_epsg
from tripkit.trip import all_pins, day_frame, fetch_bbox, pad_bbox, render_bbox


def test_utm_zone_for_xiamen_and_jinan():
    assert utm_epsg(118.1, 24.48) == 32650
    assert utm_epsg(117.0, 36.67) == 32650


def test_pad_bbox_keeps_a_minimum_margin_for_a_single_point():
    w, s, e, n = pad_bbox([117.0], [36.6], 0.2, 0.01)
    assert e - w == pytest.approx(0.02) and n - s == pytest.approx(0.02)


def test_explicit_map_bbox_wins_and_fetch_defaults_to_it():
    itin = {"map": {"bbox": [1, 2, 3, 4]}, "days": []}
    assert render_bbox(itin) == [1, 2, 3, 4]
    assert fetch_bbox(itin) == [1, 2, 3, 4]
    itin["map"]["fetch_bbox"] = [0, 1, 4, 5]
    assert fetch_bbox(itin) == [0, 1, 4, 5]


def test_render_bbox_without_map_covers_every_pin():
    itin = load(JINAN, "itinerary.json"); itin.pop("map")
    W, S, E, N = render_bbox(itin)
    assert all(W < p["lon"] < E and S < p["lat"] < N for p in all_pins(itin))


def test_day_frame_covers_the_days_pins():
    for d in load(JINAN, "itinerary.json")["days"]:
        W, S, E, N = day_frame(d)
        assert all(W <= p["lon"] <= E and S <= p["lat"] <= N for p in d["pins"]), d["day"]


def test_projection_round_trip_is_sub_pixel():
    proj = Proj([116.96, 36.6, 117.62, 36.74], 6000)
    for p in all_pins(load(JINAN, "itinerary.json")):
        wx, wy = proj.m2w_raw(*proj.ll2m(p["lon"], p["lat"]))
        mx, my = proj.w2m(wx, wy)
        assert proj.m2w_raw(mx, my) == pytest.approx((wx, wy), abs=0.1)


def test_projection_matches_the_saved_build_meta():
    proj = Proj.from_json(f"{JINAN}/build/proj.json")
    meta = load(JINAN, "build/meta.json")
    assert (proj.WPX, proj.HPX) == (meta["W"], meta["H"])

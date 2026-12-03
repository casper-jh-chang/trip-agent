"""Guards against Jinan's silent 0.3 km route (R-D15): fetch_bbox's north edge was 36.695, the two
Zhangqiu pins (36.6967, 36.7203) lay outside it, both snapped to the same edge node, and nothing failed.
That cost a 15-minute refetch. Pins outside the fetched area must stop the build before any download
or routing, including when the itinerary changes after a fetch and the cached graph is reused.
"""
import json
import os

import pytest

from conftest import JINAN, load, save
from tripkit import osm, routes
from tripkit.trip import Trip, pins_outside

JINAN_ORIGINAL_FETCH = [116.965, 36.605, 117.615, 36.695]


def test_pins_outside_lists_the_zhangqiu_pins():
    itin = load(JINAN, "itinerary.json")
    out = pins_outside(itin, JINAN_ORIGINAL_FETCH)
    assert [(d, n) for d, n, _ in out] == [(3, 1), (3, 2)]
    assert pins_outside(itin, itin["map"]["fetch_bbox"]) == []


def test_fetch_stops_before_downloading(copy_trip, monkeypatch):
    t = copy_trip(JINAN)
    it = load(t, "itinerary.json"); it["map"]["fetch_bbox"] = JINAN_ORIGINAL_FETCH; save(t, "itinerary.json", it)
    monkeypatch.setattr(osm, "_ox", lambda *a, **k: pytest.fail("downloaded although pins are outside fetch_bbox"))
    with pytest.raises(SystemExit) as e:
        osm.fetch(Trip(t))
    assert "day 3 pin 1" in str(e.value) and "day 3 pin 2" in str(e.value)


def test_routes_stop_when_pins_left_the_fetched_area(copy_trip):
    t = copy_trip(JINAN)
    with open(os.path.join(t, "build", "fetch_bbox.json"), "w", encoding="utf-8") as f:
        json.dump(JINAN_ORIGINAL_FETCH, f)
    with pytest.raises(SystemExit) as e:
        routes.build(Trip(t))
    assert "day 3 pin 2" in str(e.value) and "trip map fetch" in str(e.value)


def test_map_all_refetches_when_the_cached_graph_does_not_cover_the_pins(copy_trip, monkeypatch):
    from tripkit import cli, render
    t = copy_trip(JINAN)
    open(os.path.join(t, "build", "osm.pkl"), "wb").close()
    with open(os.path.join(t, "build", "fetch_bbox.json"), "w", encoding="utf-8") as f:
        json.dump(JINAN_ORIGINAL_FETCH, f)
    calls = []
    monkeypatch.setattr(osm, "fetch", lambda trip, *a: calls.append("fetch"))
    monkeypatch.setattr(render, "render_all", lambda *a: calls.append("render"))
    monkeypatch.setattr(routes, "build", lambda *a: calls.append("routes"))
    cli.main(["map", "all", t])
    assert calls == ["fetch", "render", "routes"]


def test_map_all_reuses_a_cached_graph_that_covers_the_pins(copy_trip, monkeypatch):
    from tripkit import cli, render
    t = copy_trip(JINAN)
    open(os.path.join(t, "build", "osm.pkl"), "wb").close()
    with open(os.path.join(t, "build", "fetch_bbox.json"), "w", encoding="utf-8") as f:
        json.dump(load(t, "itinerary.json")["map"]["fetch_bbox"], f)
    calls = []
    monkeypatch.setattr(osm, "fetch", lambda trip, *a: calls.append("fetch"))
    monkeypatch.setattr(render, "render_all", lambda *a: calls.append("render"))
    monkeypatch.setattr(routes, "build", lambda *a: calls.append("routes"))
    cli.main(["map", "all", t])
    assert calls == ["render", "routes"]


def test_legacy_build_is_checked_against_the_graph_it_actually_has(copy_trip, monkeypatch):
    """A build from before fetch_bbox.json existed: widening map.fetch_bbox must not hide that the cached graph is smaller."""
    import pickle
    import networkx as nx
    t = copy_trip(JINAN)
    g = nx.MultiDiGraph()
    g.add_node(1, x=116.97, y=36.61); g.add_node(2, x=117.10, y=36.69)  # graph stops south of Zhangqiu
    with open(os.path.join(t, "build", "graph.pkl"), "wb") as f:
        pickle.dump(g, f)
    open(os.path.join(t, "build", "osm.pkl"), "wb").close()
    assert not osm.cache_covers_pins(Trip(t))
    with pytest.raises(SystemExit):
        routes.build(Trip(t))


# Jinan's build cache was written by another environment's pandas and could not be read here:
# the build died with a NotImplementedError from deep inside pandas.
def test_unreadable_cache_explains_how_to_fix_it(copy_trip):
    from tripkit import render
    t = copy_trip(JINAN)
    with open(os.path.join(t, "build", "fetch_bbox.json"), "w", encoding="utf-8") as f:
        json.dump(load(t, "itinerary.json")["map"]["fetch_bbox"], f)
    for name in ("osm.pkl", "graph.pkl"):
        with open(os.path.join(t, "build", name), "wb") as f:
            f.write(b"written by another library version")
    for step in (render.render_all, routes.build):
        with pytest.raises(SystemExit) as e:
            step(Trip(t))
        assert "trip map fetch" in str(e.value)


def test_unreadable_legacy_graph_means_refetch(copy_trip):
    t = copy_trip(JINAN)
    for name in ("osm.pkl", "graph.pkl"):
        with open(os.path.join(t, "build", name), "wb") as f:
            f.write(b"written by another library version")
    assert not osm.cache_covers_pins(Trip(t))


def test_build_days_rebuilds_only_those_days(copy_trip, monkeypatch):
    from tripkit import cli, render, web, bundle, validate
    t = copy_trip(JINAN)
    calls = []
    monkeypatch.setattr(osm, "cache_covers_pins", lambda trip: True)
    monkeypatch.setattr(render, "render_all", lambda trip, days=None: calls.append(("render", days)))
    monkeypatch.setattr(routes, "build", lambda trip, days=None: calls.append(("routes", days)))
    monkeypatch.setattr(web, "build", lambda trip: calls.append(("web", None)))
    monkeypatch.setattr(bundle, "build", lambda trip: calls.append(("bundle", None)))
    monkeypatch.setattr(validate, "check", lambda trip: calls.append(("validate", None)) or ([], []))
    cli.main(["build", t, "--days", "2,3"])
    assert calls[:2] == [("render", [2, 3]), ("routes", [2, 3])]
    assert [c[0] for c in calls[2:]] == ["web", "bundle", "validate"]

"""`trip web` builds the page from itinerary.json + build meta, then validate catches drift.

Guards against: pins rendered away from their coordinates, template placeholders left in the
page, and a stale page after the itinerary changes (Xiamen: the page, the md roadbook and the
single-file copy drifted apart after revisions).
"""
import json
import re

import pytest

from conftest import JINAN, load, save
from tripkit import validate, web
from tripkit.geo import Proj
from tripkit.trip import Trip


def page_data(path):
    html = open(f"{path}/site/index.html", encoding="utf-8").read()
    return html, json.loads(re.search(r"const DATA = (\{.*?\});\n", html, re.S).group(1))


def test_page_places_every_pin_at_its_projected_coordinates(copy_trip):
    t = copy_trip(JINAN); web.build(Trip(t))
    html, data = page_data(t)
    assert "%%" not in html
    proj = Proj.from_json(f"{t}/build/proj.json")
    itin = load(t, "itinerary.json")
    for d_page, d in zip(data["days"], itin["days"]):
        assert [p["t"] for p in d_page["pins"]] == [p["t"] for p in d["pins"]]
        for pp, p in zip(d_page["pins"], d["pins"]):
            assert pp["p"] == pytest.approx(proj.ll2w(p["lon"], p["lat"]), abs=0.1)


def test_validate_flags_a_stale_page(copy_trip):
    t = copy_trip(JINAN); web.build(Trip(t))
    assert validate.check(Trip(t))[0] == []
    it = load(t, "itinerary.json"); it["days"][0]["pins"][0]["t"] = "改过名字的地方"
    save(t, "itinerary.json", it)
    assert any("stale" in e for e in validate.check(Trip(t))[0])

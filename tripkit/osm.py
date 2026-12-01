"""Fetch OpenStreetMap data for a trip: street graph, roads, water, parks, coastline.

Rules learned on the Xiamen build:
- retain_all=True, otherwise islands (Gulangyu) lose their streets.
- maptoposter draws no sea: we fetch natural=coastline separately and build the sea polygon.
- Overpass is slow for city-size boxes: long timeout + on-disk cache.
"""
import json
import os
import pickle
import time
import urllib.parse
import urllib.request

from .trip import Trip, fetch_bbox, render_bbox
from .geo import utm_epsg

UA = {"User-Agent": "trip-agent/0.1 (open-source trip planner)"}
OVERPASS = "https://overpass-api.de/api/interpreter"


def _ox(trip, cache=None):
    import osmnx as ox
    ox.settings.requests_timeout = 300
    ox.settings.overpass_settings = "[out:json][timeout:{timeout}]{maxsize}"
    ox.settings.use_cache = True
    ox.settings.cache_folder = cache or os.path.join(trip.build, "oxcache")
    return ox


def fetch_coast(bbox, out):
    W, S, E, N = bbox
    q = f'[out:json][timeout:180];way["natural"="coastline"]({S},{W},{N},{E});out geom;'
    req = urllib.request.Request(OVERPASS, data=urllib.parse.urlencode({"data": q}).encode(), headers=UA)
    data = json.load(urllib.request.urlopen(req, timeout=240))
    json.dump(data, open(out, "w"))
    return len(data.get("elements", []))


def fetch(trip: Trip, cache=None, coast_file=None):
    itin = trip.itinerary
    fb = fetch_bbox(itin); rb = render_bbox(itin)
    epsg = utm_epsg((rb[0] + rb[2]) / 2, (rb[1] + rb[3]) / 2)
    ox = _ox(trip, cache)
    t = time.time()
    g = ox.graph_from_bbox(tuple(fb), network_type="all", truncate_by_edge=True, simplify=True, retain_all=True)
    print("graph", len(g.nodes), len(g.edges), round(time.time() - t), "s", flush=True)
    pickle.dump(g, open(os.path.join(trip.build, "graph.pkl"), "wb"))
    edges = ox.graph_to_gdfs(g, nodes=False)[["highway", "geometry"]].to_crs(epsg)
    water = ox.features_from_bbox(tuple(fb), tags={"natural": ["water", "bay", "strait"], "waterway": "riverbank"})
    parks = ox.features_from_bbox(tuple(fb), tags={"leisure": "park", "landuse": "grass"})
    keep = lambda df: df[df.geometry.type.isin(["Polygon", "MultiPolygon"])][["geometry"]].to_crs(epsg)
    pickle.dump({"edges": edges, "water": keep(water), "parks": keep(parks), "epsg": epsg}, open(os.path.join(trip.build, "osm.pkl"), "wb"))
    coast_out = os.path.join(trip.build, "coast.json")
    if coast_file:
        import shutil; shutil.copy(coast_file, coast_out); n = "copied"
    elif itin.get("map", {}).get("coast", True):
        n = fetch_coast(rb, coast_out)
    else:
        json.dump({"elements": []}, open(coast_out, "w")); n = 0
    print("osm done: edges", len(edges), "water", len(water), "parks", len(parks), "coast", n, round(time.time() - t), "s")

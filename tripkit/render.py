"""Render the overview map and one detailed crop per day in a maptoposter theme.

Road classes, colours and widths follow maptoposter (MIT, github.com/originalankur/maptoposter).
Sea comes from the OSM coastline ("land is on the left of a coastline way").
Map text is never drawn here: labels live in the page, without outlines or halos.
"""
import json
import os
import pickle

import numpy as np

from .geo import Proj
from .trip import Trip, render_bbox, day_frame, load_cache

HERE = os.path.dirname(__file__)
RANK = [("motorway", ["motorway", "motorway_link"], 1.2), ("primary", ["trunk", "trunk_link", "primary", "primary_link"], 1.0),
        ("secondary", ["secondary", "secondary_link"], 0.8), ("tertiary", ["tertiary", "tertiary_link"], 0.6),
        ("residential", ["residential", "living_street", "unclassified"], 0.4)]
ORDER = ["default", "residential", "tertiary", "secondary", "primary", "motorway"]


def theme(name):
    return json.load(open(os.path.join(HERE, "themes", f"{name}.json"), encoding="utf-8"))


def road_class(h):
    h = h[0] if isinstance(h, list) and h else h
    for k, ts, w in RANK:
        if h in ts:
            return k, w
    return "default", 0.4


def sea_polygon(trip: Trip, proj: Proj):
    """Sea polygon in metres for the overview bbox (cached in build/sea.pkl)."""
    cache = os.path.join(trip.build, "sea.pkl")
    if os.path.exists(cache):
        try:
            return pickle.load(open(cache, "rb"))
        except Exception:
            pass  # sea.pkl is derived from coast.json: rebuild it below
    import geopandas as gpd
    from shapely.geometry import LineString, box
    from shapely.ops import linemerge, unary_union, polygonize
    W0, S0, E0, N0 = proj.bbox
    coast = json.load(open(os.path.join(trip.build, "coast.json"), encoding="utf-8"))
    lines = [LineString([(p["lon"], p["lat"]) for p in el["geometry"]]) for el in coast.get("elements", []) if el.get("geometry") and len(el["geometry"]) > 1]
    B = box(W0, S0, E0, N0)
    bb = gpd.GeoSeries([B], crs=4326).to_crs(proj.epsg)
    if not lines:
        sea = bb.difference(bb.iloc[0])  # no coast in view: no sea
        pickle.dump(sea, open(cache, "wb")); return sea
    merged = linemerge(lines); merged = list(merged.geoms) if hasattr(merged, "geoms") else [merged]
    segs = []
    for c in (l.intersection(B) for l in merged):
        if c.is_empty: continue
        segs += [c] if c.geom_type == "LineString" else [g for g in getattr(c, "geoms", []) if g.geom_type == "LineString"]
    faces = list(polygonize(unary_union(segs + [B.boundary])))

    def is_land(face):
        rp = face.representative_point(); best = min(merged, key=lambda l: l.distance(rp)); cs = list(best.coords); md, side = 1e9, 0
        for (x1, y1), (x2, y2) in zip(cs, cs[1:]):
            d = LineString([(x1, y1), (x2, y2)]).distance(rp)
            if d < md: md, side = d, (x2 - x1) * (rp.y - y1) - (y2 - y1) * (rp.x - x1)
        return side > 0

    land = unary_union([f for f in faces if f.area > 1e-8 and is_land(f)])
    land_g = gpd.GeoSeries([land], crs=4326).to_crs(proj.epsg)
    sea = bb.difference(land_g.iloc[0])
    pickle.dump(sea, open(cache, "wb"))
    return sea


def crop_params(frame_m, proj, override=None):
    """Crop margin factor and pixel width. Small frames get a generous 2.6x crop at 3000 px;
    a frame spanning a large part of the map gets a tight crop at higher resolution."""
    if override:
        return override
    (ax, ay), (bx, by) = frame_m
    span = (bx - ax) / (proj.X1 - proj.X0)
    return (1.15, 5000) if span > 0.35 else (2.6, 3000)


def render_all(trip: Trip, days=None, overview=True, wpx=6000):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    from PIL import Image

    itin = trip.itinerary
    proj = Proj(render_bbox(itin), wpx)
    proj.to_json(os.path.join(trip.build, "proj.json"))
    D = load_cache(trip, "osm.pkl")
    sea_g = sea_polygon(trip, proj)
    t = theme(itin.get("map", {}).get("theme", "copper_patina"))
    mapdir = os.path.join(trip.site, "map"); os.makedirs(mapdir, exist_ok=True)

    groups = {}
    for h, geom in zip(D["edges"]["highway"], D["edges"]["geometry"]):
        k, w = road_class(h)
        gs = [geom] if geom.geom_type == "LineString" else list(getattr(geom, "geoms", []))
        groups.setdefault(k, (w, []))[1].extend(np.asarray(g.coords) for g in gs)

    def render(xl, yl, px_w, path, wscale=1.0, dpi=200):
        w_in = px_w / dpi; h_in = w_in * (yl[1] - yl[0]) / (xl[1] - xl[0])
        fig = plt.figure(figsize=(w_in, h_in), dpi=dpi, facecolor=t["bg"]); ax = fig.add_axes((0, 0, 1, 1)); ax.set_facecolor(t["bg"])
        if len(sea_g) and not sea_g.iloc[0].is_empty:
            sea_g.plot(ax=ax, facecolor=t["water"], edgecolor="none", zorder=0.4)
        if len(D["water"]): D["water"].plot(ax=ax, facecolor=t["water"], edgecolor="none", zorder=0.5)
        if len(D["parks"]): D["parks"].plot(ax=ax, facecolor=t["parks"], edgecolor="none", zorder=0.8)
        for z, k in enumerate(ORDER):
            if k not in groups: continue
            w, segs = groups[k]; col = t.get(f"road_{k}", t["road_default"])
            ax.add_collection(LineCollection(segs, colors=col, linewidths=w * wscale, capstyle="round", joinstyle="round", zorder=1 + z * 0.1))
        ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect("equal", adjustable="box"); ax.axis("off")
        tmp = path.rsplit(".", 1)[0] + ".png"
        fig.savefig(tmp, dpi=dpi, facecolor=t["bg"]); plt.close(fig)
        im = Image.open(tmp).convert("RGB"); im.save(path, "WEBP", quality=82, method=6); os.remove(tmp)
        return im.size

    meta_path = os.path.join(trip.build, "meta.json")
    meta = json.load(open(meta_path, encoding="utf-8")) if (days and os.path.exists(meta_path)) else {"W": proj.WPX, "H": proj.HPX, "frames": {}, "crops": {}}
    if overview and not days:
        print("overview", render((proj.X0, proj.X1), (proj.Y0, proj.Y1), proj.WPX, os.path.join(mapdir, "overview.webp"), wscale=1.6, dpi=300), flush=True)
    for d in itin["days"]:
        n = d["day"]
        if days and n not in days: continue
        w0, s0, e0, n0 = day_frame(d)
        a = proj.ll2m(w0, s0); b = proj.ll2m(e0, n0)
        cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; hw, hh = (b[0] - a[0]) / 2, (b[1] - a[1]) / 2
        k, pxw = crop_params((a, b), proj, tuple(d["crop_params"]) if d.get("crop_params") else None)
        hw2, hh2 = max(hw, hh * 1.25) * k, max(hh, hw / 1.6) * k
        xl, yl = (cx - hw2, cx + hw2), (cy - hh2, cy + hh2)
        size = render(xl, yl, pxw, os.path.join(mapdir, f"day{n}.webp"), wscale=1.0, dpi=300)
        p0, p1 = proj.m2w(xl[0], yl[1]), proj.m2w(xl[1], yl[0])
        meta["crops"][str(n)] = [p0[0], p0[1], round(p1[0] - p0[0], 1), round(p1[1] - p0[1], 1)]
        f0, f1 = proj.m2w(a[0], b[1]), proj.m2w(b[0], a[1])
        meta["frames"][str(n)] = [f0[0], f0[1], round(f1[0] - f0[0], 1), round(f1[1] - f0[1], 1)]
        print("day", n, size, flush=True)
    meta["theme"] = t
    json.dump(meta, open(meta_path, "w", encoding="utf-8"), ensure_ascii=False)
    print("render ok", proj.WPX, proj.HPX)

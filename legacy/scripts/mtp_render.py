"""Render Xiamen in maptoposter themes (same road hierarchy colours/widths), plus sea from OSM coastline.
usage: mtp_render.py <scratch> <outdir> <theme> <mode: previews|full>"""
import os, json, math, pickle, sys
import numpy as np, geopandas as gpd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from shapely.geometry import LineString, box
from shapely.ops import linemerge, unary_union, polygonize
from pyproj import Transformer
from PIL import Image

S, OUT, THEME_NAME, MODE = sys.argv[1:5]
TH = lambda n: json.load(open(f"{S}/mtp/themes/{n}.json"))
D = pickle.load(open(f"{S}/mtpdata/xm_osm.pkl", "rb"))
tf = Transformer.from_crs(4326, 32650, always_xy=True)

# ---- land from OSM coastline (land on the left of coastline ways) ----
W0, S0, E0, N0 = 117.99, 24.412, 118.285, 24.600
coast = json.load(open(f"{S}/osm/coast.json"))
lines = [LineString([(p["lon"], p["lat"]) for p in el["geometry"]]) for el in coast["elements"] if el.get("geometry") and len(el["geometry"]) > 1]
merged = linemerge(lines); merged = list(merged.geoms) if hasattr(merged, "geoms") else [merged]
B = box(W0, S0, E0, N0)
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
land_g = gpd.GeoSeries([land], crs=4326).to_crs(32650)
bb = gpd.GeoSeries([B], crs=4326).to_crs(32650)
sea_g = bb.difference(land_g.iloc[0])

X0, Y0 = tf.transform(W0, S0); X1, _ = tf.transform(E0, S0); _, Y1 = tf.transform(W0, N0)
X0 = max(X0, tf.transform(W0, N0)[0]); X1 = min(X1, tf.transform(E0, N0)[0])  # inner rectangle
WPX = 6000; HPX = round(WPX * (Y1 - Y0) / (X1 - X0))
def wpx(x, y): return [round((x - X0) / (X1 - X0) * WPX, 1), round((Y1 - y) / (Y1 - Y0) * HPX, 1)]
def ll2w(lon, lat): return wpx(*tf.transform(lon, lat))

# ---- roads as line collections, sorted so major roads draw on top ----
RANK = [("motorway", ["motorway", "motorway_link"], 1.2), ("primary", ["trunk", "trunk_link", "primary", "primary_link"], 1.0),
        ("secondary", ["secondary", "secondary_link"], 0.8), ("tertiary", ["tertiary", "tertiary_link"], 0.6),
        ("residential", ["residential", "living_street", "unclassified"], 0.4)]
def cls(h):
    h = h[0] if isinstance(h, list) and h else h
    for k, ts, w in RANK:
        if h in ts: return k, w
    return "default", 0.4
groups = {}
for h, geom in zip(D["edges"]["highway"], D["edges"]["geometry"]):
    k, w = cls(h)
    gs = [geom] if geom.geom_type == "LineString" else list(getattr(geom, "geoms", []))
    groups.setdefault(k, (w, []))[1].extend(np.asarray(g.coords) for g in gs)
ORDER = ["default", "residential", "tertiary", "secondary", "primary", "motorway"]

def render(theme, xl, yl, px_w, path, wscale=1.0, dpi=200):
    t = TH(theme); w_in = px_w / dpi; h_in = w_in * (yl[1] - yl[0]) / (xl[1] - xl[0])
    fig = plt.figure(figsize=(w_in, h_in), dpi=dpi, facecolor=t["bg"]); ax = fig.add_axes((0, 0, 1, 1)); ax.set_facecolor(t["bg"])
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
    im = Image.open(tmp).convert("RGB"); im.save(path, "WEBP", quality=82, method=6)
    return im.size

if MODE == "previews":
    for th in ["copper_patina", "ocean", "warm_beige", "japanese_ink", "midnight_blue", "forest"]:
        print(th, render(th, (X0, X1), (Y0, Y1), 1600, f"{OUT}/prev_{th}.webp", wscale=0.55), flush=True)
    sys.exit()

# ---- full set for the page ----
FR = {1: (118.0785, 24.4315, 118.0960, 24.4470), 2: (118.1130, 24.4210, 118.1700, 24.4570), 3: (118.0645, 24.4555, 118.0905, 24.4800),
      4: (118.0495, 24.4385, 118.0800, 24.4815), 5: (118.1220, 24.5120, 118.1860, 24.5500)}
KPX = {}   # day 5 spans most of the island: tight margin, higher pixel width
ONLY = [int(x) for x in os.environ.get('DAYS', '').split(',') if x]   # re-render just these days, keep the rest
meta = json.load(open(f"{OUT}/meta.json")) if ONLY else {"W": WPX, "H": HPX, "theme": TH(THEME_NAME), "frames": {}, "crops": {}}
if not ONLY: print("overview", render(THEME_NAME, (X0, X1), (Y0, Y1), WPX, f"{OUT}/overview.webp", wscale=1.6, dpi=300), flush=True)
for d, (w0, s0, e0, n0) in FR.items():
    if ONLY and d not in ONLY: continue
    a = tf.transform(w0, s0); b = tf.transform(e0, n0)
    cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; hw, hh = (b[0] - a[0]) / 2, (b[1] - a[1]) / 2
    k, pxw = KPX.get(d, (2.6, 3000)); hw2, hh2 = max(hw, hh * 1.25) * k, max(hh, hw / 1.6) * k   # generous crop around the frame
    xl, yl = (cx - hw2, cx + hw2), (cy - hh2, cy + hh2)
    size = render(THEME_NAME, xl, yl, pxw, f"{OUT}/day{d}.webp", wscale=1.0, dpi=300)
    p0, p1 = wpx(xl[0], yl[1]), wpx(xl[1], yl[0])
    meta["crops"][str(d)] = [p0[0], p0[1], round(p1[0] - p0[0], 1), round(p1[1] - p0[1], 1)]
    f0, f1 = wpx(a[0], b[1]), wpx(b[0], a[1])
    meta["frames"][str(d)] = [f0[0], f0[1], round(f1[0] - f0[0], 1), round(f1[1] - f0[1], 1)]
    print("day", d, size, flush=True)
json.dump(meta, open(f"{OUT}/meta.json", "w"), ensure_ascii=False)
json.dump({"ll2w": None}, open(f"{OUT}/.ok", "w"))
# expose a lon/lat -> world helper table for the page builder
pts = json.load(open(f"{S}/osm/pins_ll.json")) if False else None
import pickle as _p; _p.dump({"X0": X0, "X1": X1, "Y0": Y0, "Y1": Y1, "WPX": WPX, "HPX": HPX}, open(f"{OUT}/proj.pkl", "wb"))
print("meta ok", WPX, HPX)

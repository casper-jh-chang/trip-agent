"""Per-day vector layers (roads/water/parks/sea clipped to the day crop) + real street routes between consecutive pins.
usage: mtp_vec.py <scratch> <page_dir>"""
import json, math, pickle, re, sys
import networkx as nx, osmnx as ox, geopandas as gpd
from shapely.geometry import box, LineString, Point
from shapely.ops import unary_union, substring

S, PAGE = sys.argv[1], sys.argv[2]
PJ = pickle.load(open(f"{S}/mtpout/proj.pkl", "rb"))
X0, X1, Y0, Y1, WPX, HPX = PJ["X0"], PJ["X1"], PJ["Y0"], PJ["Y1"], PJ["WPX"], PJ["HPX"]
kx, ky = WPX / (X1 - X0), HPX / (Y1 - Y0)
w2m = lambda wx, wy: (X0 + wx / kx, Y1 - wy / ky)
m2w = lambda x, y: ((x - X0) * kx, (Y1 - y) * ky)
html = open(f"{PAGE}/index.html").read()
DATA = json.loads(re.search(r"const DATA = (\{.*?\});\n", html, re.S).group(1))

ox.settings.use_cache = True; ox.settings.cache_folder = f"{S}/mtpdata/oxcache"; ox.settings.requests_timeout = 300; ox.settings.overpass_settings = "[out:json][timeout:{timeout}]{maxsize}"
G = ox.graph_from_bbox((118.035, 24.418, 118.212, 24.566), network_type="all", truncate_by_edge=True, simplify=True, retain_all=True)
GP = ox.project_graph(G, to_crs=32650)
BAD = {"motorway", "motorway_link", "trunk", "trunk_link"}
def _hw(h): return set(h) if isinstance(h, list) else {h}
GP.remove_edges_from([(u, v, k) for u, v, k, dd in GP.edges(keys=True, data=True) if _hw(dd.get("highway")) & BAD])
GP.remove_nodes_from(list(nx.isolates(GP)))
GP = ox.convert.to_undirected(GP)  # walking: ignore one-way rules
OSM = pickle.load(open(f"{S}/mtpdata/xm_osm.pkl", "rb"))

def fmt(coords):
    pts = [m2w(x, y) for x, y in coords]
    return "M" + "L".join(f"{a:.1f},{b:.1f}" for a, b in pts)

def geoms(g):
    if g.is_empty: return []
    return list(g.geoms) if hasattr(g, "geoms") else [g]

def line_d(g):
    return "".join(fmt(l.coords) for l in geoms(g) if l.geom_type == "LineString" and len(l.coords) > 1)

def poly_d(g):
    out = []
    for p in geoms(g):
        if p.geom_type != "Polygon": continue
        for r in [p.exterior] + list(p.interiors):
            out.append(fmt(r.coords) + "Z")
    return "".join(out)

def cls(h):
    h = h[0] if isinstance(h, list) and h else h
    for k, ts in [("motorway", ["motorway", "motorway_link"]), ("primary", ["trunk", "trunk_link", "primary", "primary_link"]),
                  ("secondary", ["secondary", "secondary_link"]), ("tertiary", ["tertiary", "tertiary_link"]),
                  ("residential", ["residential", "living_street", "unclassified"])]:
        if h in ts: return k
    return "default"

# land & sea within the overview box (reuse the render's coastline logic result via the render module would be heavy; rebuild quickly)
sys.argv = [sys.argv[0], S, "/tmp", "copper_patina", "previews"]
exec_globals = {}
src = open(f"{S}/mtp_render.py").read().split("# ---- roads as line collections")[0]
exec(src, exec_globals)
SEA = exec_globals["sea_g"].iloc[0]

def node_xy(n): return (GP.nodes[n]["x"], GP.nodes[n]["y"])
def edge_geom(ed, u, v):
    return ed["geometry"] if "geometry" in ed else LineString([node_xy(u), node_xy(v)])
def oriented(ed, u, v):
    cs = list(edge_geom(ed, u, v).coords)
    if math.dist(cs[0], node_xy(u)) > math.dist(cs[-1], node_xy(u)): cs = cs[::-1]
    return cs
def snap(pt):
    """project a pin onto its nearest street edge; return (edge key, oriented geom u->v, offset, [(node, coords P->node, dist)], snap dist)"""
    u, v, k = ox.distance.nearest_edges(GP, pt[0], pt[1])
    g = LineString(oriented(GP.edges[u, v, k], u, v))
    d = g.project(Point(pt))
    to_u = list(substring(g, d, 0).coords) if d > 0 else [node_xy(u)]
    to_v = list(substring(g, d, g.length).coords) if d < g.length else [node_xy(v)]
    return ((min(u, v), max(u, v), k), g, d, [(u, to_u, d), (v, to_v, g.length - d)], g.distance(Point(pt)))

def leg(pa, pb):
    """street route between two points (each projected onto its nearest street edge); (coords, metres) or None"""
    sa, sb = snap(pa), snap(pb)
    best = None
    if sa[0] == sb[0]:
        g = sa[1]; best = (abs(sa[2] - sb[2]), list(substring(g, sa[2], sb[2]).coords), None)
    for ua, ca, la in sa[3]:
        for ub, cb, lb in sb[3]:
            try: L = nx.shortest_path_length(GP, ua, ub, weight="length") + la + lb
            except nx.NetworkXNoPath: continue
            if best is None or L < best[0]: best = (L, (ua, ca), (ub, cb))
    if best is None: return None
    if best[2] is None: return [pa] + best[1] + [pb], best[0]
    (ua, ca), (ub, cb) = best[1], best[2]
    route = nx.shortest_path(GP, ua, ub, weight="length")
    coords = [pa] + ca
    for u, v in zip(route, route[1:]):
        ed = min(GP.get_edge_data(u, v).values(), key=lambda x: x.get("length", 1e9))
        coords += oriented(ed, u, v)
    return coords + cb[::-1] + [pb], best[0]

VIA = {(5, 3, 4): 1}   # day 5: Fenghuangli -> back to the hotel (pin 1) for luggage -> airport
FERRY = {(4, 1, 2), (4, 7, 8)}
for d in DATA["days"]:
    if __import__("os").environ.get("DAYS") and str(d["day"]) not in __import__("os").environ["DAYS"].split(","): continue
    day = d["day"]; c = d["crop"]
    a = w2m(c[0], c[1] + c[3]); b = w2m(c[0] + c[2], c[1])
    B = box(a[0], a[1], b[0], b[1])
    out = {"roads": {}, "routes": []}
    e = OSM["edges"]; sub = e[e.intersects(B)]
    groups = {}
    for h, g in zip(sub["highway"], sub["geometry"]):
        groups.setdefault(cls(h), []).append(g.intersection(B).simplify(1.2))
    for k, gs in groups.items():
        out["roads"][k] = "".join(line_d(g) for g in gs)
    out["sea"] = poly_d(SEA.intersection(B).simplify(2))
    out["water"] = poly_d(unary_union([g for g in OSM["water"].geometry if g.intersects(B)]).intersection(B).simplify(1.5)) if len(OSM["water"]) else ""
    out["parks"] = poly_d(unary_union([g for g in OSM["parks"].geometry if g.intersects(B)]).intersection(B).simplify(1.5)) if len(OSM["parks"]) else ""
    pins = sorted(d["pins"], key=lambda p: p["n"])
    for p, q in zip(pins, pins[1:]):
        pa, pb = w2m(*p["p"]), w2m(*q["p"])
        if (day, p["n"], q["n"]) in FERRY:
            mx, my = (pa[0] + pb[0]) / 2 - (pb[1] - pa[1]) * .15, (pa[1] + pb[1]) / 2 + (pb[0] - pa[0]) * .15
            out["routes"].append({"a": p["n"], "b": q["n"], "ferry": True, "d": fmt([pa, (mx, my), pb]), "km": round(math.dist(pa, pb) / 1000, 1)})
            continue
        stops = [pa] + ([w2m(*next(x for x in pins if x["n"] == VIA[(day, p["n"], q["n"])])["p"])] if (day, p["n"], q["n"]) in VIA else []) + [pb]
        legs = [leg(u, v) for u, v in zip(stops, stops[1:])]
        if any(l is None for l in legs):
            out["routes"].append({"a": p["n"], "b": q["n"], "ferry": True, "d": fmt([pa, pb]), "km": round(math.dist(pa, pb) / 1000, 1)}); continue
        coords = legs[0][0] + [c for l in legs[1:] for c in l[0][1:]]; L = sum(l[1] for l in legs)
        ln = LineString(coords).simplify(0.8)
        out["routes"].append({"a": p["n"], "b": q["n"], "ferry": False, "d": fmt(ln.coords), "km": round(L / 1000, 1),
                              "ratio": round(L / max(1, math.dist(pa, pb)), 2), "via": len(stops) > 2})
    json.dump(out, open(f"{PAGE}/map/day{day}.vec.json", "w"), separators=(",", ":"))
    print("day", day, {k: len(v) for k, v in out["roads"].items()}, "routes", [(r["a"], r["b"], r["km"], r.get("ratio"), r.get("via"), r["ferry"]) for r in out["routes"]], flush=True)

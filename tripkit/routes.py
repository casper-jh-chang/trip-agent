"""Per-day vector layers + real street routes between consecutive pins.

Output: site/map/day{n}.vec.json = {roads:{class: "M..L.."}, sea, water, parks, routes:[{a,b,ferry,d,km,ratio}]}

Rules learned on the Xiamen build:
- Walking graph, motorway/trunk removed (otherwise routes snap onto expressways), one-way ignored.
- Each pin is projected onto its nearest street *edge* (not node) so no straight line cuts through hills.
- Legs that need a stop in between (e.g. back to the hotel for luggage) use routes.via.
- Ferry legs are drawn as a gentle arc and flagged ferry=true (dotted on the page).
"""
import json
import math
import os
import pickle

from .geo import Proj
from .render import road_class, sea_polygon
from .trip import Trip, load_cache, require_inside

BAD = {"motorway", "motorway_link", "trunk", "trunk_link"}


def build(trip: Trip, days=None):
    from .osm import fetched_bbox
    fb = fetched_bbox(trip)
    if fb is None:
        load_cache(trip, "graph.pkl")  # exits with the reason and the fix
    require_inside(trip.itinerary, fb, "the fetched street graph", "Run `trip map fetch` again so the graph covers every pin.")
    import networkx as nx
    import osmnx as ox
    from shapely.geometry import box, LineString, Point
    from shapely.ops import unary_union, substring

    itin = trip.itinerary
    proj = Proj.from_json(os.path.join(trip.build, "proj.json"))
    meta = json.load(open(os.path.join(trip.build, "meta.json"), encoding="utf-8"))
    OSM = load_cache(trip, "osm.pkl")
    SEA = sea_polygon(trip, proj).iloc[0]
    G = load_cache(trip, "graph.pkl")
    GP = ox.project_graph(G, to_crs=proj.epsg)
    hw = lambda h: set(h) if isinstance(h, list) else {h}
    GP.remove_edges_from([(u, v, k) for u, v, k, dd in GP.edges(keys=True, data=True) if hw(dd.get("highway")) & BAD])
    GP.remove_nodes_from(list(nx.isolates(GP)))
    GP = ox.convert.to_undirected(GP)

    def fmt(coords):
        return "M" + "L".join(f"{a:.1f},{b:.1f}" for a, b in (proj.m2w_raw(x, y) for x, y in coords))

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

    def node_xy(n): return (GP.nodes[n]["x"], GP.nodes[n]["y"])

    def edge_geom(ed, u, v): return ed["geometry"] if "geometry" in ed else LineString([node_xy(u), node_xy(v)])

    def oriented(ed, u, v):
        cs = list(edge_geom(ed, u, v).coords)
        if math.dist(cs[0], node_xy(u)) > math.dist(cs[-1], node_xy(u)): cs = cs[::-1]
        return cs

    def snap(pt):
        u, v, k = ox.distance.nearest_edges(GP, pt[0], pt[1])
        g = LineString(oriented(GP.edges[u, v, k], u, v))
        d = g.project(Point(pt))
        to_u = list(substring(g, d, 0).coords) if d > 0 else [node_xy(u)]
        to_v = list(substring(g, d, g.length).coords) if d < g.length else [node_xy(v)]
        return ((min(u, v), max(u, v), k), g, d, [(u, to_u, d), (v, to_v, g.length - d)], g.distance(Point(pt)))

    def leg(pa, pb):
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

    r = itin.get("routes", {})
    VIA = {(a, b, c): p for a, b, c, p in r.get("via", [])}
    FERRY = {tuple(x) for x in r.get("ferry", [])}
    mapdir = os.path.join(trip.site, "map"); os.makedirs(mapdir, exist_ok=True)
    report = []
    for d in itin["days"]:
        day = d["day"]
        if days and day not in days: continue
        c = meta["crops"][str(day)]
        a = proj.w2m(c[0], c[1] + c[3]); b = proj.w2m(c[0] + c[2], c[1])
        B = box(a[0], a[1], b[0], b[1])
        out = {"roads": {}, "routes": []}
        e = OSM["edges"]; sub = e[e.intersects(B)]
        groups = {}
        for h, g in zip(sub["highway"], sub["geometry"]):
            groups.setdefault(road_class(h)[0], []).append(g.intersection(B).simplify(1.2))
        for k, gs in groups.items():
            out["roads"][k] = "".join(line_d(g) for g in gs)
        out["sea"] = poly_d(SEA.intersection(B).simplify(2))
        out["water"] = poly_d(unary_union([g for g in OSM["water"].geometry if g.intersects(B)]).intersection(B).simplify(1.5)) if len(OSM["water"]) else ""
        out["parks"] = poly_d(unary_union([g for g in OSM["parks"].geometry if g.intersects(B)]).intersection(B).simplify(1.5)) if len(OSM["parks"]) else ""
        pins = sorted(d["pins"], key=lambda p: p["n"])
        for p, q in zip(pins, pins[1:]):
            pa, pb = proj.ll2m(p["lon"], p["lat"]), proj.ll2m(q["lon"], q["lat"])
            if (day, p["n"], q["n"]) in FERRY:
                mx, my = (pa[0] + pb[0]) / 2 - (pb[1] - pa[1]) * .15, (pa[1] + pb[1]) / 2 + (pb[0] - pa[0]) * .15
                out["routes"].append({"a": p["n"], "b": q["n"], "ferry": True, "d": fmt([pa, (mx, my), pb]), "km": round(math.dist(pa, pb) / 1000, 1)})
                continue
            stops = [pa]
            if (day, p["n"], q["n"]) in VIA:
                vp = next(x for x in pins if x["n"] == VIA[(day, p["n"], q["n"])])
                stops.append(proj.ll2m(vp["lon"], vp["lat"]))
            stops.append(pb)
            legs = [leg(u, v) for u, v in zip(stops, stops[1:])]
            if any(l is None for l in legs):
                out["routes"].append({"a": p["n"], "b": q["n"], "ferry": True, "d": fmt([pa, pb]), "km": round(math.dist(pa, pb) / 1000, 1)})
                continue
            coords = legs[0][0] + [cc for l in legs[1:] for cc in l[0][1:]]; L = sum(l[1] for l in legs)
            ln = LineString(coords).simplify(0.8)
            out["routes"].append({"a": p["n"], "b": q["n"], "ferry": False, "d": fmt(ln.coords), "km": round(L / 1000, 1),
                                  "ratio": round(L / max(1, math.dist(pa, pb)), 2), "via": len(stops) > 2})
        json.dump(out, open(os.path.join(mapdir, f"day{day}.vec.json"), "w", encoding="utf-8"), separators=(",", ":"))
        rep = [(x["a"], x["b"], x["km"], x.get("ratio"), "ferry" if x["ferry"] else ("via" if x.get("via") else "")) for x in out["routes"]]
        report.append({"day": day, "routes": rep})
        print("day", day, "routes", rep, flush=True)
    odd = [(r["day"], x) for r in report for x in r["routes"] if x[3] and (x[3] > 3.5 and x[4] != "via")]
    if odd:
        print("WARNING detour ratio > 3.5 (check pin coordinates or add via/ferry):", odd)
    return report

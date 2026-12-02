"""Small helpers: workflow state, geocoding, deploy packaging."""
import json
import math
import os
import time
import urllib.parse
import urllib.request
import zipfile

from .trip import Trip

STAGES = ["intake", "criteria", "v1", "research", "hotel", "v3", "map", "art", "web", "qa", "deploy", "revision"]
UA = {"User-Agent": "trip-agent/0.1 (open-source trip planner)"}


# ---------- state: lets any agent (or a new session) resume where the last one stopped ----------
def state_get(trip: Trip):
    s = trip.load("state.json", default={"stage": "intake", "version": 0, "pending": [], "log": []})
    print(json.dumps(s, ensure_ascii=False, indent=1)); return s


def state_set(trip: Trip, stage=None, version=None, pending=None, note=None):
    s = trip.load("state.json", default={"stage": "intake", "version": 0, "pending": [], "log": []})
    if stage:
        assert stage in STAGES, f"stage must be one of {STAGES}"
        s["stage"] = stage
    if version is not None: s["version"] = int(version)
    if pending is not None: s["pending"] = [p for p in pending.split("|") if p]
    if note: s["log"].append({"t": time.strftime("%Y-%m-%d %H:%M"), "stage": s["stage"], "note": note})
    trip.save("state.json", s); print("state:", s["stage"], "v", s["version"], "pending", s["pending"]); return s


# ---------- geocoding (Nominatim, 1 request/second, never guess coordinates) ----------
def geocode(query, viewbox=None):
    params = {"q": query, "format": "json", "limit": 3}
    if viewbox:
        params.update({"viewbox": ",".join(map(str, viewbox)), "bounded": 1})
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(params)
    res = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
    time.sleep(1.1)
    return [{"lat": float(r["lat"]), "lon": float(r["lon"]), "name": r["display_name"][:80], "type": r.get("type", "")} for r in res]


MAX_KM_FROM_OTHER_PINS = 50
STREET_TYPES = {"residential", "primary", "secondary", "tertiary", "unclassified", "road", "street", "pedestrian", "footway", "service", "living_street"}


def km_between(lonlat_a, lonlat_b):
    (lo1, la1), (lo2, la2) = [(math.radians(x), math.radians(y)) for x, y in (lonlat_a, lonlat_b)]
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def rejection(hit, bbox, others):
    if bbox and not (bbox[0] <= hit["lon"] <= bbox[2] and bbox[1] <= hit["lat"] <= bbox[3]):
        return f"outside map.bbox {bbox}"
    if others:
        near = min(km_between((hit["lon"], hit["lat"]), o) for o in others)
        if near > MAX_KM_FROM_OTHER_PINS:
            return f"{near:.0f} km from the nearest pin"
    return None


def geocode_missing(trip: Trip):
    """Fill lon/lat for pins without coordinates, searching `q` or "<city> <title>"; implausible hits are rejected (R-D16)."""
    itin = trip.itinerary
    vb = itin.get("map", {}).get("bbox")
    others = [(p["lon"], p["lat"]) for d in itin["days"] for p in d["pins"]
              if isinstance(p.get("lon"), (int, float)) and isinstance(p.get("lat"), (int, float))]
    changed = 0
    for d in itin["days"]:
        for p in d["pins"]:
            if isinstance(p.get("lon"), (int, float)): continue
            q = p.get("q") or f"{itin.get('city_zh', '')} {p['t']}"
            hits = geocode(q, vb)
            ok = None
            for h in hits:
                why = rejection(h, vb, others)
                if why:
                    print(f"day {d['day']} pin {p['n']} {p['t']}: rejected {h['name']} ({h['lon']}, {h['lat']}): {why}")
                elif ok is None:
                    ok = h
            if ok:
                p["lon"], p["lat"] = round(ok["lon"], 4), round(ok["lat"], 4)
                p["geo_src"] = "nominatim: " + ok["name"] + ("（街道级）" if ok.get("type") in STREET_TYPES else "")
                others.append((p["lon"], p["lat"])); changed += 1
                print(f"day {d['day']} pin {p['n']} {p['t']} <- {ok['name']}")
            else:
                print(f"day {d['day']} pin {p['n']} {p['t']}: no plausible result for '{q}'; set lon/lat by hand or refine q")
    trip.save("itinerary.json", itin); print("geocoded", changed, "pins (check them on the map)")


# ---------- local http server for `trip qa` (R-C5) ----------
class serve:
    """Serve a folder on a free localhost port for the duration of a with-block; yields the base URL."""
    def __init__(self, folder):
        self.folder = folder

    def __enter__(self):
        import functools, http.server, threading
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=self.folder)
        handler.log_message = lambda *a: None
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        return f"http://127.0.0.1:{self.httpd.server_address[1]}/"

    def __exit__(self, *exc):
        self.httpd.shutdown(); self.httpd.server_close()


# ---------- deploy packaging ----------
def pack(trip: Trip):
    out = os.path.join(trip.dist, f"{trip.slug}-site.zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for base, _, files in os.walk(trip.site):
            for f in files:
                if f.endswith((".html", ".webp", ".json", ".png", ".svg")):
                    full = os.path.join(base, f); z.write(full, os.path.relpath(full, trip.site))
    print("pack ok", out, round(os.path.getsize(out) / 1e6, 1), "MB"); return out

"""Small helpers: workflow state, geocoding, deploy packaging."""
import json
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
    return [{"lat": float(r["lat"]), "lon": float(r["lon"]), "name": r["display_name"][:80]} for r in res]


def geocode_missing(trip: Trip):
    """Fill lon/lat for pins that have a `q` (search text) but no coordinates. Prints candidates for review."""
    itin = trip.itinerary
    vb = itin.get("map", {}).get("bbox")
    changed = 0
    for d in itin["days"]:
        for p in d["pins"]:
            if isinstance(p.get("lon"), (int, float)): continue
            q = p.get("q") or f"{itin.get('city_zh', '')} {p['t']}"
            hits = geocode(q, vb) or geocode(q)
            print(f"day {d['day']} pin {p['n']} {p['t']} <- {q}:", hits[:2])
            if hits:
                p["lon"], p["lat"] = round(hits[0]["lon"], 4), round(hits[0]["lat"], 4); p["geo_src"] = "nominatim: " + hits[0]["name"]; changed += 1
    trip.save("itinerary.json", itin); print("geocoded", changed, "pins (check them on the map)")


# ---------- deploy packaging ----------
def pack(trip: Trip):
    out = os.path.join(trip.dist, f"{trip.slug}-site.zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for base, _, files in os.walk(trip.site):
            for f in files:
                if f.endswith((".html", ".webp", ".json", ".png", ".svg")):
                    full = os.path.join(base, f); z.write(full, os.path.relpath(full, trip.site))
    print("pack ok", out, round(os.path.getsize(out) / 1e6, 1), "MB"); return out

"""Trip folder layout and loading.

trips/<slug>/
  preferences.json   itinerary.json   research.json   hotels.json   state.json
  roadbook.md        CHANGELOG.md
  build/   (generated, not committed: osm cache, graph, meta, projection)
  site/    (index.html, map/, art/)
  dist/    (single-file html, deploy zip)
  art/inbox/  (manually generated model images to ingest)
"""
import json
import os
import pickle
from dataclasses import dataclass


@dataclass
class Trip:
    root: str

    def p(self, *parts):
        return os.path.join(self.root, *parts)

    @property
    def build(self):
        d = self.p("build"); os.makedirs(d, exist_ok=True); return d

    @property
    def site(self):
        d = self.p("site"); os.makedirs(d, exist_ok=True); return d

    @property
    def dist(self):
        d = self.p("dist"); os.makedirs(d, exist_ok=True); return d

    def load(self, name, default=None):
        path = self.p(name)
        if not os.path.exists(path):
            if default is not None:
                return default
            raise FileNotFoundError(f"{path} not found")
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    def save(self, name, data):
        path = self.p(name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        return path

    @property
    def itinerary(self):
        return self.load("itinerary.json")

    @property
    def slug(self):
        return self.itinerary.get("slug") or os.path.basename(os.path.abspath(self.root))


def load_cache(trip, name):
    """Read build/<name>. A cache written by another version of pandas / geopandas / osmnx cannot be unpickled."""
    path = os.path.join(trip.build, name)
    try:
        with open(path, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        raise SystemExit(f"{path} is missing: run `trip map fetch {trip.root}` first.")
    except Exception as e:
        raise SystemExit(f"{path} cannot be read here ({type(e).__name__}); it was probably written by another version of the map libraries. "
                         f"Run `trip map fetch {trip.root}` to rebuild it.")


def all_pins(itin):
    return [p for d in itin["days"] for p in d["pins"]]


def pins_outside(itin, bbox):
    """Pins outside bbox [W, S, E, N] as (day, n, title); pins without coordinates are skipped."""
    W, S, E, N = bbox
    return [(d["day"], p["n"], p.get("t", "")) for d in itin["days"] for p in d["pins"]
            if isinstance(p.get("lon"), (int, float)) and isinstance(p.get("lat"), (int, float))
            and not (W <= p["lon"] <= E and S <= p["lat"] <= N)]


def require_inside(itin, bbox, what, fix):
    out = pins_outside(itin, bbox)
    if out:
        pins = "; ".join(f"day {d} pin {n} {t}" for d, n, t in out)
        raise SystemExit(f"{len(out)} pin(s) outside {what} {list(bbox)}: {pins}. {fix}")


def pad_bbox(lons, lats, frac=0.2, min_deg=0.01):
    w, e, s, n = min(lons), max(lons), min(lats), max(lats)
    dx = max((e - w) * frac, min_deg); dy = max((n - s) * frac, min_deg)
    return [round(w - dx, 4), round(s - dy, 4), round(e + dx, 4), round(n + dy, 4)]


def render_bbox(itin):
    """Overview canvas [W, S, E, N]. Explicit map.bbox wins; otherwise all pins + 20% margin."""
    m = itin.get("map", {})
    if m.get("bbox"):
        return m["bbox"]
    pins = all_pins(itin)
    return pad_bbox([p["lon"] for p in pins], [p["lat"] for p in pins], 0.2, 0.02)


def fetch_bbox(itin):
    """Street network / water / parks extent. Defaults to the overview canvas."""
    return itin.get("map", {}).get("fetch_bbox") or render_bbox(itin)


def day_frame(day):
    """Focus area of one day [W, S, E, N]: explicit frame, or the day's pins + 15% (at least ~600 m)."""
    if day.get("frame_ll"):
        return day["frame_ll"]
    return pad_bbox([p["lon"] for p in day["pins"]], [p["lat"] for p in day["pins"]], 0.15, 0.006)

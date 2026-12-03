"""Inline every local asset into one HTML file that opens from disk (offline).

Only web fonts still load from the network; without it the system font is used.
"""
import base64
import json
import os
import re

from .trip import Trip


def build(trip: Trip):
    site = trip.site
    t = open(os.path.join(site, "index.html"), encoding="utf-8").read()
    b64 = lambda path, mime: f"data:{mime};base64," + base64.b64encode(open(os.path.join(site, path), "rb").read()).decode()
    ndays = len(trip.itinerary["days"])
    A = {f"map/day{d}.webp": b64(f"map/day{d}.webp", "image/webp") for d in range(1, ndays + 1)}
    for k in sorted(set(re.findall(r'"k": "([\w-]+)"', t))):
        if os.path.exists(os.path.join(site, "art", k + ".webp")):
            A[f"art/{k}.webp"] = b64(f"art/{k}.webp", "image/webp")
    V = {d: json.load(open(os.path.join(site, f"map/day{d}.vec.json"), encoding="utf-8")) for d in range(1, ndays + 1)}

    def rep(a, b):
        nonlocal t
        assert t.count(a) == 1, (t.count(a), a)
        t = t.replace(a, b)

    rep('<img src="map/overview.webp"', '<img src="' + b64("map/overview.webp", "image/webp") + '"')
    rep("im.src = `map/day${d.day}.webp`;", "im.src = __A[`map/day${d.day}.webp`];")
    rep('<img src="art/${h.k}.webp"', '<img src="${__A[`art/${h.k}.webp`]}"')
    rep("fetch(`map/day${d.day}.vec.json`).then(r => r.json())", "Promise.resolve(__V[d.day])")
    shim = "<script>const __A = " + json.dumps(A) + ";\nconst __V = " + json.dumps(V, separators=(",", ":")) + ";</script>\n"
    i = t.index("<script")
    t = t[:i] + shim + t[i:]
    out = os.path.join(trip.dist, f"{trip.slug}.html")
    open(out, "w", encoding="utf-8").write(t)
    print("bundle ok", out, round(len(t) / 1e6, 1), "MB")
    return out

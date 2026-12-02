"""Consistency checks between preferences, itinerary, roadbook and the built page.

Catches the mistakes we made by hand on the Xiamen build: an excluded place sneaking back,
a pin without coordinates or popup text, a landmark card without an image, the roadbook
and the page drifting apart after a revision.
"""
import json
import os
import re

from .candidates import Ctx, candidate_warnings
from .trip import Trip


def consistency_issues(trip: Trip, itin, prefs):
    errs, warns = [], []
    excl = [x for x in prefs.get("exclude", []) if x]
    for d in itin["days"]:
        ns = [p["n"] for p in d["pins"]]
        if ns != list(range(1, len(ns) + 1)):
            errs.append(f"day {d['day']}: pins must be numbered 1..n in visiting order, got {ns}")
        for p in d["pins"]:
            if not isinstance(p.get("lon"), (int, float)) or not isinstance(p.get("lat"), (int, float)):
                errs.append(f"day {d['day']} pin {p.get('n')}: missing lon/lat (geocode it, never guess)")
            if not p.get("info") or len(p["info"]) != 2:
                errs.append(f"day {d['day']} pin {p.get('n')} {p.get('t')}: missing info [intro, [[k, v], ...]]")
            elif len(re.findall(r"[。.!！?？]", p["info"][0])) > 2:
                warns.append(f"day {d['day']} pin {p['n']}: intro should be two sentences or fewer")
            for x in excl:
                if x in p["t"]:
                    errs.append(f"day {d['day']} pin {p['n']} '{p['t']}' matches excluded '{x}'")
        for s in d.get("sched", []):
            if s[2] is not None and s[2] not in ns:
                errs.append(f"day {d['day']}: schedule row '{s[1]}' points to missing pin {s[2]}")
        for h in d.get("hl", []):
            if h.get("pin") is not None and h["pin"] not in ns:
                errs.append(f"day {d['day']}: landmark {h['k']} points to missing pin {h['pin']}")
            c = h.get("card") or {}
            for f in ("time", "en", "p", "see", "facts"):
                if not c.get(f):
                    errs.append(f"day {d['day']}: landmark {h['k']} card missing '{f}'")
            if not os.path.exists(os.path.join(trip.p("site", "art"), h["k"] + ".webp")):
                warns.append(f"day {d['day']}: landmark {h['k']} has no site/art/{h['k']}.webp yet")
    md = trip.p("roadbook.md")
    if os.path.exists(md):
        text = open(md, encoding="utf-8").read()
        for d in itin["days"]:
            for p in d["pins"]:
                key = re.split(r"[ ·（(]", p["t"])[0]
                if key and key not in text:
                    warns.append(f"roadbook.md does not mention '{key}' (day {d['day']} pin {p['n']})")
        for x in excl:
            if x in text:
                errs.append(f"roadbook.md mentions excluded '{x}'")
    page = trip.p("site", "index.html")
    if os.path.exists(page):
        m = re.search(r"const DATA = (\{.*?\});\n", open(page, encoding="utf-8").read(), re.S)
        if m:
            pd = json.loads(m.group(1))
            a = [[p["t"] for p in d["pins"]] for d in pd["days"]]
            b = [[p["t"] for p in d["pins"]] for d in itin["days"]]
            if a != b:
                errs.append("site/index.html is stale: rebuild with `trip web`")
    return errs, warns


def check(trip: Trip):
    itin = trip.itinerary
    prefs = trip.load("preferences.json", default={})
    errs, warns = consistency_issues(trip, itin, prefs)
    warns += candidate_warnings(Ctx.load(trip, itin, prefs))
    for e in errs: print("ERROR", e)
    for w in warns: print("WARN ", w)
    print(f"validate: {len(errs)} errors, {len(warns)} warnings")
    return errs, warns

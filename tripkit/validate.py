"""Consistency checks between preferences, itinerary, roadbook and the built page.

Catches the mistakes we made by hand on the Xiamen build: an excluded place sneaking back,
a pin without coordinates or popup text, a landmark card without an image, the roadbook
and the page drifting apart after a revision.
"""
import json
import os
import re

from .budget import issues as budget_issues
from .candidates import Ctx, candidate_warnings
from .misc import km_between
from .trip import Trip

BUSINESS_KINDS = {"hotel", "food", "bar", "cafe"}
BUSINESS_WORDS = re.compile(r"酒店|宾馆|民宿|客栈|饭店|餐厅|菜馆|面馆|咖啡|酒吧|酒馆|店$")
ISOLATED_KM = 30
IS_PLACE, IN_DISTRICT, NAMED_AFTER, CONTAINS = "is_place", "in_district", "named_after", "contains"
FACT_KEYS = {"门票", "开放", "营业", "预约", "船票", "价格", "人均"}


def _names(title):
    """'沙坡尾 · 涠霖甜品（大学路店）' -> ['沙坡尾', '涠霖甜品']"""
    return [n for n in (re.split(r"[（(]", part)[0].strip() for part in str(title).split("·")) if len(n) >= 2]


def fact_source_warnings(itin, places, roadbook):
    """R-D3: a ticket, hours or price fact with a number needs a source, or must say 待核实."""
    m = re.search(r"^## 来源\s*$", roadbook, re.M)
    sources = roadbook[m.end():] if m else ""
    verified = [n for p in places if p.get("verdict") == "keep" and p.get("dianping") for n in _names(p.get("name", ""))]
    linked = [n for n in re.findall(r"\[([^\]]+)\]\(", sources) if len(n) >= 2]

    def sourced(title, row):
        value = str(row[1])
        if len(row) >= 3 and str(row[2]).strip() or "待核实" in value or not re.search(r"\d", value):
            return True
        names = _names(title)
        return (any(n in sources for n in names) or any(n in v or v in n for n in names for v in verified)
                or any(n in value for n in linked + verified))

    out = []
    for d in itin["days"]:
        pins = {p["n"]: p for p in d["pins"]}
        rows = [(f"day {d['day']} pin {p['n']} {p.get('t', '')}", p.get("t", ""), r) for p in d["pins"]
                for r in ((p.get("info") or [None, []])[1] if isinstance(p.get("info"), list) and len(p["info"]) == 2 else [])]
        for h in d.get("hl", []):
            title = pins.get(h.get("pin"), {}).get("t", "") or h.get("t", "")
            rows += [(f"day {d['day']} card {h.get('t', '')}", f"{title} · {h.get('t', '')}", r) for r in (h.get("card") or {}).get("facts", [])]
        for where, title, row in rows:
            if isinstance(row, list) and len(row) >= 2 and row[0] in FACT_KEYS and not sourced(title, row):
                out.append(f"[R-D3] {where}: {row[0]} '{row[1]}' has no source; add it as a third item [key, value, \"source, date\"], "
                           f"list the place under ## 来源 in roadbook.md, or mark it 待核实")
    return out


def exclude_hit(pin, name, kind):
    """How a pin relates to one exclude[] entry (R-P4, R-P6), or None when it does not mention it."""
    title = str(pin.get("t", ""))
    if name not in title:
        return None
    if re.split(r"[（(]", title)[0].strip() == name:
        return IS_PLACE
    if kind == "district":
        return IN_DISTRICT
    if pin.get("kind") in BUSINESS_KINDS or BUSINESS_WORDS.search(title):
        return NAMED_AFTER
    return CONTAINS


def consistency_issues(trip: Trip, itin, prefs):
    errs, warns = [], []
    excl = [x for x in (prefs.get("exclude") or []) if isinstance(x, str) and x]
    kinds = {e.get("name"): e.get("kind") for e in (prefs.get("exclude_kind") or []) if isinstance(e, dict)}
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
                hit = exclude_hit(p, x, kinds.get(x, "place"))
                if hit == IS_PLACE:
                    errs.append(f"day {d['day']} pin {p['n']} '{p['t']}' matches excluded '{x}'")
                elif hit == IN_DISTRICT:
                    warns.append(f"day {d['day']} pin {p['n']} '{p['t']}' is in excluded district '{x}'; ask the traveller whether the whole district is off (R-P6)")
                elif hit == CONTAINS:
                    warns.append(f"day {d['day']} pin {p['n']} '{p['t']}' contains excluded '{x}'; check it is a different place")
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
    pts = [(d["day"], p["n"], (p["lon"], p["lat"])) for d in itin["days"] for p in d["pins"]
           if isinstance(p.get("lon"), (int, float)) and isinstance(p.get("lat"), (int, float))]
    for day, n, xy in pts:
        others = [o for dd, nn, o in pts if (dd, nn) != (day, n)]
        if others and min(km_between(xy, o) for o in others) > ISOLATED_KM:
            warns.append(f"day {day} pin {n} is isolated: over {ISOLATED_KM} km from every other pin (wrong geocode?)")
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
                warns.append(f"roadbook.md mentions excluded '{x}'; fine in 避雷 or as part of another name, otherwise remove it")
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
    ctx = Ctx.load(trip, itin, prefs)
    warns += candidate_warnings(ctx)
    warns += [f"[R-D17] {m}" for m in budget_issues(itin.get("summary"))]
    warns += fact_source_warnings(itin, ctx.places, ctx.roadbook)
    for e in errs: print("ERROR", e)
    for w in warns: print("WARN ", w)
    print(f"validate: {len(errs)} errors, {len(warns)} warnings")
    return errs, warns

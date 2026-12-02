"""Candidate-pool rules from the Jinan run (docs/RULES.md R-P7, R-P8, R-D11, R-D13, R-D14, R-H4).

A rule stays quiet when its input fields are absent, except where the absence is the mistake
(no tier, no meal slot, an unanswered intake question).
"""
import os
import re
from dataclasses import dataclass, field

from .criteria import HYPE, _name, unresolved_refs

HYPE_NEUTRAL = tuple(c for c, pts in HYPE.items() if pts["none"] == 0)

# Latin words match whole words only ("bar" must not match "barbecue").
CATEGORY_WORDS = [
    ("meal", r"菜|烧烤|烤肉|面|火锅|海鲜|饭|\bbarbecue\b|\bbbq\b|\bseafood\b|\bnoodles?\b"),
    ("bar", r"酒吧|酒馆|精酿|清吧|\btaproom\b|\blivehouse\b|\bbar\b"),
    ("cafe", r"咖啡|\bcoffee\b|\bcafe\b"),
    ("street", r"街区|市集|老街"),
    ("sight", r"景点|公园|古城|博物馆|寺"),
    ("snack", r"小吃|甜品|早餐|\bdessert\b|\bbreakfast\b"),
]
NOT_NEGATED = r"(?<!不是)(?<!非)(?<!不){}"
HYPE = re.compile(NOT_NEGATED.format("(网红|打卡)"))
ALLOWED_BAR_DROP = re.compile(r"排队|客流|人多|拥挤|不好喝|难喝|不好吃|难吃|出品|不值")
SMALL_SAMPLE = re.compile(r"样本|评价太少|评价少|评价不足")
TIER_LABEL = {"core": "核心", "near": "近郊", "far": "远郊"}
MAIN_MEALS = ("lunch", "dinner")
TRAVELLER_NAMED_HOTELS = "fixed"  # hotels.branch value; R-H1 verifies those hotels instead of widening the search


def _list(x):
    return [i for i in x if isinstance(i, dict)] if isinstance(x, list) else []


def _dict(x):
    return x if isinstance(x, dict) else {}


@dataclass
class Ctx:
    """The trip as the rules see it: shapes are normalised here, once, so rules never re-check types."""
    prefs: dict
    itin: dict
    assumed: str = ""
    visit: dict = field(default_factory=dict)
    places: list = field(default_factory=list)
    shortlist: list = field(default_factory=list)
    named_hotels: bool = False
    roadbook: str = ""
    criteria: dict = None

    @classmethod
    def load(cls, trip, itin, prefs):
        prefs = _dict(prefs)
        md = trip.p("roadbook.md")
        hotels = _dict(trip.load("hotels.json", default={}))
        assumptions = prefs.get("assumptions")
        return cls(
            prefs=prefs,
            itin=itin,
            assumed=" ".join(a for a in assumptions if isinstance(a, str)) if isinstance(assumptions, list) else "",
            visit=_dict(prefs.get("visit")),
            places=_list(_dict(trip.load("research.json", default={})).get("places")),
            shortlist=_list(hotels.get("shortlist")),
            named_hotels=hotels.get("branch") == TRAVELLER_NAMED_HOTELS or bool(_dict(prefs.get("lodging")).get("fixed_hotels")),
            roadbook=open(md, encoding="utf-8").read() if os.path.exists(md) else "",
            criteria=_load_criteria(trip),
        )


def _load_criteria(trip):
    if not os.path.exists(trip.p("criteria.json")):
        return None
    return trip.load("criteria.json")


def category(place):
    if place.get("category"):
        return place["category"]
    t = str(place.get("type") or "").lower()
    return next((c for c, pattern in CATEGORY_WORDS if re.search(pattern, t)), None)


def slot_of(place):
    """(day, meal) for a lunch/dinner slot, None when there is no such slot, "bad" when it is malformed."""
    s = place.get("slot")
    if s is None:
        return None
    if not isinstance(s, dict) or not isinstance(s.get("day"), int) or not isinstance(s.get("meal"), str):
        return "bad"
    return (s["day"], s["meal"]) if s["meal"] in MAIN_MEALS else None


def short(name):
    return re.split(r"[（(]", str(name))[0].strip()


def rule_intake(c: Ctx):
    if not c.visit and not re.search(r"第一次|首次|first.?time", c.assumed):
        yield "preferences.visit is unanswered and assumptions[] does not say what was assumed"
    if "photo_need" not in c.prefs and not re.search(r"出片|拍照|photo", c.assumed):
        yield "preferences.photo_need is unanswered and assumptions[] does not say what was assumed"
    if c.visit.get("first_time") is False:
        for d in c.itin["days"]:
            marks = {p["n"] for p in d["pins"] if p.get("kind") == "landmark"} | {h["pin"] for h in d.get("hl", []) if h.get("pin") is not None}
            if len(marks) > 1:
                yield f"day {d['day']}: repeat visitor but {len(marks)} landmarks (pins {sorted(marks)}); keep one, give the rest to everyday, nearby or niche places"


def rule_tiers(c: Ctx):
    if not c.places:
        return
    present = {p["tier"] for p in c.places if p.get("tier")}
    if not present:
        yield "research.json records no tier; list core / near / far candidates"
        return
    for tier in ("core", "near", "far"):
        if tier in present:
            continue
        label = TIER_LABEL[tier]
        if not any(label in line and "没有" in line for line in c.roadbook.splitlines()):
            yield f"no {tier} ({label}) candidate and the roadbook has no line explaining why (e.g. '- {label}：这层没有，原因是……')"


def rule_small_sample(c: Ctx):
    for p in c.places:
        if p.get("verdict") != "drop":
            continue
        score = _dict(p.get("dianping")).get("score")
        if SMALL_SAMPLE.search(str(p.get("reason", ""))) and (score is None or score >= 4.5):
            yield f"'{p.get('name')}' dropped for a thin sample; keep it with risks: 评价样本少"


def rule_local_meals(c: Ctx):
    slots = {}
    for p in c.places:
        key = slot_of(p)
        if key == "bad":
            yield f"'{p.get('name')}' has a malformed slot (needs integer day and meal); it is not counted"
        elif key and p.get("verdict") == "keep":
            slots.setdefault(key, []).append(p)
    if not slots and any(category(p) == "meal" and p.get("verdict") == "keep" for p in c.places):
        yield "meal candidates carry no slot {day, meal}; local-specialty coverage cannot be checked"
    for (day, meal), ps in sorted(slots.items()):
        if not any(p.get("local_specialty") for p in ps):
            yield f"day {day} {meal}: no local-specialty candidate (chains and fast food are fallbacks only)"
    lines = c.roadbook.splitlines()
    for p in c.places:
        if p.get("chain") and p.get("verdict") == "keep":
            hits = [l for l in lines if short(p.get("name", "")) in l]
            if hits and not any("连锁" in l for l in hits):
                yield f"'{p.get('name')}' is a chain but the roadbook line does not say 连锁"


def rule_hype(c: Ctx):
    photo = c.prefs.get("photo_need")
    for p in c.places:
        reason = str(p.get("reason", ""))
        if p.get("verdict") != "drop" or not HYPE.search(reason):
            continue
        cat = category(p)
        if cat in HYPE_NEUTRAL and not ALLOWED_BAR_DROP.search(reason):
            yield f"'{p.get('name')}' ({cat}) dropped for being 网红; bars, cafes and snacks are dropped only for crowds/queues or bad food and drinks"
        elif photo == "high" and cat in ("meal", "sight"):
            yield f"'{p.get('name')}' ({cat}) dropped for being 网红 although photo_need is high"


def rule_hotels(c: Ctx):
    if not c.shortlist or c.named_hotels:
        return
    districts = {h["district"] for h in c.shortlist if h.get("district")}
    if len(districts) < 2:
        yield f"hotel shortlist covers {len(districts)} district(s) {sorted(districts)}; add a non-core district (CBD, station, new town)"
    schemes = {h.get("scheme") for h in c.shortlist}
    for s in ("location_first", "comfort_first"):
        if s not in schemes:
            yield f"hotel shortlist has no {s} option"
    for h in c.shortlist:
        ctrip = _dict(h.get("ctrip"))
        if ctrip.get("price") is not None and not (h.get("price_date") or ctrip.get("date")):
            yield f"'{h.get('name')}' has a price but no price_date"


def rule_criteria(c: Ctx):
    if not c.places:
        return
    if c.criteria is None:
        yield "research.json exists but there is no criteria.json; run `trip criteria draft`, show criteria.md, confirm before searching"
        return
    if not isinstance(c.criteria, dict):
        yield "criteria.json is not an object; regenerate it with `trip criteria draft`"
        return
    if c.criteria.get("confirmed") is not True:
        yield "criteria.json is not confirmed by the traveller (`trip criteria confirm` after they agree)"
    for ref in unresolved_refs(c.criteria):
        yield f"criteria.json cites source {ref}, which is not in sources or proposals"
    cats = _dict(c.criteria.get("categories"))
    for k, cat in cats.items():
        cat = _dict(cat)
        names = [str(h.get("name", "")) for h in c.shortlist] if k == "hotel" else [str(p.get("name", "")) for p in c.places]
        if k == "sight":
            names += [str(p.get("t", "")) for d in c.itin.get("days", []) for p in d.get("pins", [])]
        pool = "\n".join(names)
        for name in map(_name, _dict(cat.get("seed")).get("names") or []):
            if short(name) not in pool:
                yield f"{k}: '{name}' must be verified (seed) but is not in the candidates"
        for nc in cat.get("not_criteria", []):
            for term in _dict(nc).get("terms", []):
                for p in c.places:
                    if p.get("verdict") == "drop" and category(p) == k and re.search(NOT_NEGATED.format(re.escape(str(term))), str(p.get("reason", ""))):
                        yield f"'{p.get('name')}' ({k}) dropped for '{term}', which the criteria list as not a criterion ({nc.get('what')})"


RULES = [("R-P9", rule_criteria), ("R-P7", rule_intake), ("R-P8", rule_tiers), ("R-D11", rule_small_sample),
         ("R-D13", rule_local_meals), ("R-D14", rule_hype), ("R-H4", rule_hotels)]


def candidate_warnings(c: Ctx):
    return [f"[{rid}] {msg}" for rid, rule in RULES for msg in rule(c)]

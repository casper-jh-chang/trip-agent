"""Compare a trip folder produced by some agent against a golden example (default: examples/xiamen-2026/trip).

Scores each pipeline stage so we can see *which step* falls short and why:
intake -> research -> hotel -> planner -> map -> art -> web -> qa.
"""
import json
import os
import re

from .trip import Trip

QUESTION_KEYS = ["destination", "origin", "dates", "tz", "party", "transport", "budget", "style", "pace", "wake_time", "night_end",
                 "food", "bar", "lodging", "limits", "must", "exclude", "fixed_blocks", "deliverables", "art"]
ROADBOOK_SECTIONS = ["总览", "出发前", "住宿", "Day 1", "雨天", "天气", "避雷", "来源"]


def _load(p):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return None


def _names(itin):
    return [p["t"] for d in itin.get("days", []) for p in d.get("pins", [])] if itin else []


def _key(s):
    return re.split(r"[ ·（(/]", s)[0]


def compare(trip: Trip, golden: Trip):
    rows = []
    add = lambda stage, item, ok, detail="": rows.append((stage, item, ok, detail))
    P = lambda name: trip.p(name)

    # intake
    prefs = _load(P("preferences.json"))
    add("intake", "preferences.json exists", prefs is not None)
    if prefs:
        cov = [k for k in QUESTION_KEYS if prefs.get(k) not in (None, "", [], {})]
        add("intake", "questionnaire coverage", len(cov) >= 15, f"{len(cov)}/{len(QUESTION_KEYS)} filled; missing {[k for k in QUESTION_KEYS if k not in cov]}")
        add("intake", "assumptions recorded", bool(prefs.get("assumptions")), str(prefs.get("assumptions", ""))[:80])
    crit = _load(P("criteria.json"))
    add("intake", "search criteria confirmed (R-P9)", bool(crit and crit.get("confirmed")), "missing" if crit is None else f"confirmed={crit.get('confirmed')}")

    # research
    res = _load(P("research.json"))
    add("research", "research.json exists", res is not None)
    if res:
        places = res.get("places", [])
        keep = [p for p in places if p.get("verdict") == "keep"]; drop = [p for p in places if p.get("verdict") == "drop"]
        both = [p for p in keep if p.get("xhs") and p.get("dianping")]
        add("research", "keeps verified on two sources (R-D6)", keep and len(both) == len(keep), f"{len(both)}/{len(keep)} keeps have both xhs and dianping")
        add("research", "drops have reasons", all(p.get("reason") for p in drop), f"{len(drop)} drops")
        dated = [p for p in keep if (p.get("dianping") or {}).get("url") and res.get("queried")]
        add("research", "sources linked and dated (R-D3)", keep and len(dated) == len(keep), f"{len(dated)}/{len(keep)}")
        longq = [q for p in places for x in p.get("xhs", []) for q in [x.get("quote", "")] if len(q) > 15]
        add("research", "quotes <= 15 chars (R-D9)", not longq, f"{len(longq)} too long")
        add("research", "marketing screening happened", any(x.get("signal") in ("marketing", "mixed") for p in places for x in p.get("xhs", [])) or bool(drop), "")

    # hotel
    hot = _load(P("hotels.json"))
    add("hotel", "hotels.json exists", hot is not None)
    if hot:
        add("hotel", "branch chosen (fixed/loyalty/funnel)", hot.get("branch") in ("fixed", "loyalty", "funnel"), str(hot.get("branch")))
        sl = hot.get("shortlist", [])
        add("hotel", "candidates carry score, dated price, issues", sl and all((h.get("ctrip") or {}).get("date") and h.get("issues") for h in sl), f"{len(sl)} candidates")
        add("hotel", "decision written back", bool((hot.get("decision") or {}).get("nights")), "")

    # planner
    itin = _load(P("itinerary.json")); gold = golden.itinerary
    add("planner", "itinerary.json exists", itin is not None)
    if itin:
        add("planner", "same number of days as golden", len(itin.get("days", [])) == len(gold["days"]), f"{len(itin.get('days', []))} vs {len(gold['days'])}")
        a, b = set(map(_key, _names(itin))), set(map(_key, _names(gold)))
        ov = a & b
        add("planner", "place overlap with golden (info only)", True, f"{len(ov)}/{len(b)} golden places reused; new: {sorted(a - b)[:12]}")
        pins = [p for d in itin.get("days", []) for p in d.get("pins", [])]
        add("planner", "every pin geocoded", pins and all(isinstance(p.get("lon"), (int, float)) for p in pins), f"{sum(isinstance(p.get('lon'), (int, float)) for p in pins)}/{len(pins)}")
        add("planner", "every pin has popup info", pins and all(p.get("info") and len(p["info"]) == 2 for p in pins), "")
        hl = [h for d in itin.get("days", []) for h in d.get("hl", [])]
        full = [h for h in hl if all((h.get("card") or {}).get(f) for f in ("time", "en", "p", "see", "facts"))]
        add("planner", "landmark cards complete", hl and len(full) == len(hl), f"{len(full)}/{len(hl)} (golden {sum(len(d.get('hl', [])) for d in gold['days'])})")
        add("planner", "scene notes for art", hl and all(h.get("scene") for h in hl), f"{sum(bool(h.get('scene')) for h in hl)}/{len(hl)}")
        if prefs:
            bad = [p["t"] for p in pins for x in prefs.get("exclude", []) if x and x in p["t"]]
            add("planner", "nothing from exclude[] (R-P4)", not bad, str(bad))
    md = P("roadbook.md")
    if os.path.exists(md):
        text = open(md, encoding="utf-8").read()
        miss = [s for s in ROADBOOK_SECTIONS if s not in text]
        add("planner", "roadbook has all sections", not miss, f"missing {miss}")
        add("planner", "shop lines use 'score · reviews · price'", bool(re.search(r"\d\.\d · \d+ 条 · \d+ 元", text)), "")
        add("planner", "no revision notes in delivery copy (R-P3)", not re.search(r"相对 v\d|改动和理由|换掉了什么", text), "")
    else:
        add("planner", "roadbook.md exists", False)
    add("planner", "CHANGELOG.md exists", os.path.exists(P("CHANGELOG.md")))
    st = _load(P("state.json"))
    add("planner", "state.json tracks stage", bool(st and st.get("stage")), str((st or {}).get("stage")))

    # map / art / web / qa
    nd = len((itin or {}).get("days", []))
    add("map", "overview + day crops rendered", os.path.exists(P("site/map/overview.webp")) and all(os.path.exists(P(f"site/map/day{i}.webp")) for i in range(1, nd + 1)))
    add("map", "vector routes built", nd and all(os.path.exists(P(f"site/map/day{i}.vec.json")) for i in range(1, nd + 1)))
    if nd and os.path.exists(P("site/map/day1.vec.json")):
        ratios = [r.get("ratio") for i in range(1, nd + 1) for r in (_load(P(f"site/map/day{i}.vec.json")) or {}).get("routes", []) if r.get("ratio")]
        add("map", "routes look real (detour 1.0-3.5)", ratios and all(1.0 <= x <= 3.5 for x in ratios), f"min {min(ratios, default=0)} max {max(ratios, default=0)}")
    hl = [h for d in (itin or {}).get("days", []) for h in d.get("hl", [])]
    add("art", "every landmark has an image", hl and all(os.path.exists(P(f"site/art/{h['k']}.webp")) for h in hl), f"{sum(os.path.exists(P(f'site/art/{h[chr(107)]}.webp')) for h in hl)}/{len(hl)}")
    add("art", "manifest with prompts", os.path.exists(P("art/manifest.json")))
    add("web", "site/index.html built", os.path.exists(P("site/index.html")))
    add("web", "single-file bundle", os.path.isdir(P("dist")) and any(f.endswith(".html") for f in os.listdir(P("dist"))))
    qa = P("qa/report.md")
    if os.path.exists(qa):
        t = open(qa, encoding="utf-8").read()
        add("qa", "browser QA passes", "FAIL" not in t, f"{t.count('**FAIL**')} failing checks")
    else:
        add("qa", "browser QA was run", False)

    # report
    lines = [f"# Compare: {trip.root}  vs  {golden.root}", "", "| stage | check | ok | detail |", "|---|---|---|---|"]
    lines += [f"| {s} | {i} | {'ok' if o else '**GAP**'} | {str(d).replace('|', '/')} |" for s, i, o, d in rows]
    by = {}
    for s, _, o, _ in rows:
        by.setdefault(s, [0, 0]); by[s][0] += bool(o); by[s][1] += 1
    lines += ["", "## Score by stage", "", "| stage | passed |", "|---|---|"] + [f"| {s} | {a}/{b} |" for s, (a, b) in by.items()]
    out = trip.p("qa", "compare.md"); os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write("\n".join(lines))
    print("\n".join(lines))
    return rows

"""Build site/index.html from itinerary.json + rendered map layers + art.

The template keeps the exact interaction behaviour of the Xiamen build (paging, fly-to camera,
zoom, hover routes, glass popups, spot cards...). Colours in the template are the copper_patina
values; they are swapped for the trip's theme here, so a different maptoposter theme re-skins
the whole page consistently (highlight = accent of the same hue, lighter; never a new hue).
"""
import colorsys
import json
import os
import re
import shutil

from .geo import Proj
from .trip import Trip

HERE = os.path.dirname(__file__)

# copper_patina reference values used literally in the template
REF = {"bg": "#E8F0F0", "water": "#C0D8D8", "text": "#2A5A5A", "parks": "#D8E8E0", "road_motorway": "#B87333",
       "road_primary": "#5A8A8A", "road_secondary": "#6B9E9E", "road_tertiary": "#88B4B4", "road_residential": "#A8CCCC"}


def _hex(c):
    c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _to_hex(rgb):
    return "#%02X%02X%02X" % tuple(max(0, min(255, round(v))) for v in rgb)


def _mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def _lighten(rgb, l_add, s_mul=1.0):
    h, l, s = colorsys.rgb_to_hls(*[v / 255 for v in rgb])
    r, g, b = colorsys.hls_to_rgb(h, min(1, l + l_add), min(1, s * s_mul))
    return (r * 255, g * 255, b * 255)


def palette(t):
    """Derived UI colours. For copper_patina these reproduce the hand-tuned Xiamen values."""
    acc = _hex(t.get("road_motorway", "#B87333")); ink = _hex(t["text"]); bg = _hex(t["bg"])
    return {
        "accent": acc, "ink": ink, "bg": bg,
        "sub": _mix(ink, bg, 0.22),
        "hover": _lighten(acc, 0.12, 1.0),        # #B87333 -> ~#DE9A5E
        "halo": _lighten(acc, 0.32, 0.95),        # -> ~#F6D6B2
        "accent_light": _lighten(acc, 0.06), "accent_dark": _mix(acc, (0, 0, 0), 0.15),
    }


def recolor(html, t):
    if t.get("name", "").lower().startswith("copper patina"):
        return html  # template already carries these exact colours
    pal = palette(t)
    pairs = {REF[k]: t.get(k, t.get("road_default", REF[k])) for k in REF}
    pairs.update({"#5A8080": _to_hex(pal["sub"]), "#DE9A5E": _to_hex(pal["hover"]), "#F6D6B2": _to_hex(pal["halo"]),
                  "#C98546": _to_hex(pal["accent_light"]), "#9C5F29": _to_hex(pal["accent_dark"])})
    for a, b in pairs.items():
        html = re.sub(re.escape(a), b, html, flags=re.I)
    rgb = lambda c: ",".join(str(round(v)) for v in c)
    for a, b in {"42,90,90": rgb(pal["ink"]), "184,115,51": rgb(pal["accent"]), "222,154,94": rgb(pal["hover"]), "246,214,178": rgb(pal["halo"])}.items():
        html = html.replace(f"rgba({a},", f"rgba({b},")
    return html


def base_mask(overrun):
    sides = [s for s in ("top", "bottom", "left", "right") if overrun.get(s)]
    if not sides:
        return "#base{}"
    to = {"top": "to top", "bottom": "to bottom", "left": "to left", "right": "to right"}
    g = ",".join(f"linear-gradient({to[s]},#000 95.5%,transparent 100%)" for s in sides)
    comp = "" if len(sides) == 1 else ";-webkit-mask-composite:source-in;mask-composite:intersect"
    return f"#base{{-webkit-mask-image:{g};mask-image:{g}{comp}}}"


def page_summary(s):
    """Summary page data: structured budget items become the same three text columns as before (R-D17)."""
    from .budget import display_rows, total
    s = s if isinstance(s, dict) else {}
    budget = s.get("budget") or []
    return {"budget_title": s.get("budget_title", "预算"), "budget": display_rows(budget),
            "total": total(budget) or s.get("total", ""), "checklist": s.get("checklist") or []}


def build(trip: Trip):
    itin = trip.itinerary
    proj = Proj.from_json(os.path.join(trip.build, "proj.json"))
    meta = json.load(open(os.path.join(trip.build, "meta.json"), encoding="utf-8"))
    t = meta.get("theme") or json.load(open(os.path.join(HERE, "themes", itin.get("map", {}).get("theme", "copper_patina") + ".json"), encoding="utf-8"))
    W = proj.ll2w

    days = []
    for d in itin["days"]:
        dd = {k: d[k] for k in ("day", "date", "en", "area", "stay", "sched", "move")}
        dd["pins"] = [{"n": p["n"], "t": p["t"], "p": W(p["lon"], p["lat"]), "s": p.get("side", "r"), "i": p.get("info")} for p in d["pins"]]
        dd["frame"] = meta["frames"][str(d["day"])]; dd["crop"] = meta["crops"][str(d["day"])]
        dd["hl"] = [{"k": h["k"], "t": h["t"], "c": h["c"], "pin": h.get("pin"), "card": h.get("card")} for h in d.get("hl", [])]
        days.append(dd)
    m = itin.get("map", {})
    ov = m.get("overview") or proj.bbox  # [W, S, E, N] shown on cover / summary
    a, b = W(ov[0], ov[3]), W(ov[2], ov[1])
    data = {
        "W": meta["W"], "H": meta["H"], "pxPerM": proj.px_per_m, "days": days,
        "labels": [{"t": l[0], "p": W(l[1], l[2])} for l in m.get("labels", [])],
        "island": [a[0], a[1], round(b[0] - a[0], 1), round(b[1] - a[1], 1)],
        "credits": [{"t": h["t"]} for d in itin["days"] for h in d.get("hl", [])],
        "cover_sub": itin.get("cover_sub", ""), "summary": page_summary(itin.get("summary") or {}),
        "notes": {"day_foot": itin.get("notes", {}).get("day_foot", "车程为估算。"), "art_credit": itin.get("notes", {}).get("art_credit", "")},
        "overrun": m.get("overrun", {}),
    }
    c = itin.get("center") or [(ov[0] + ov[2]) / 2, (ov[1] + ov[3]) / 2]
    coords = f"{abs(c[1]):.4f}° {'N' if c[1] >= 0 else 'S'} · {abs(c[0]):.4f}° {'E' if c[0] >= 0 else 'W'}"
    html = open(os.path.join(HERE, "templates", "page.tpl.html"), encoding="utf-8").read()
    html = html.replace("#base{-webkit-mask-image:linear-gradient(to bottom,#000 95.5%,transparent 100%);mask-image:linear-gradient(to bottom,#000 95.5%,transparent 100%)}", base_mask(data["overrun"]))
    for k, v in {"%%PAGE_TITLE%%": itin.get("page_title", ""), "%%CITY_EN%%": itin.get("city_en", ""), "%%TITLE_ZH%%": itin.get("title_zh", ""),
                 "%%COORDS%%": coords, "%%DATE_LINE%%": itin.get("date_line", "")}.items():
        html = html.replace(k, v)
    html = html.replace("%%DATA%%", json.dumps(data, ensure_ascii=False))
    html = recolor(html, t)
    out = os.path.join(trip.site, "index.html")
    open(out, "w", encoding="utf-8").write(html)
    # art: only the images the page uses
    artdir = os.path.join(trip.site, "art"); os.makedirs(artdir, exist_ok=True)
    missing = [h["k"] for d in itin["days"] for h in d.get("hl", []) if not os.path.exists(os.path.join(artdir, h["k"] + ".webp"))]
    if missing:
        print("WARNING missing art (run `trip art post`):", missing)
    print("web ok", out, len(html))
    return out

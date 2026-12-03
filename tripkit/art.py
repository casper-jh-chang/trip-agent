"""Landmark model images: prompts, ingest, post-process, quality checks, review gallery.

Backends that *produce* the images (api / browser / manual / svg) are described in
skills/trip-art/SKILL.md. This module does everything that is the same for all of them.
"""
import json
import os
import re
import shutil
import unicodedata

from .trip import Trip

HERE = os.path.dirname(os.path.dirname(__file__))
ART_SKILL = os.path.join(HERE, "skills", "trip-art", "assets")


def landmarks(itin):
    return [(d["day"], h) for d in itin["days"] for h in d.get("hl", [])]


def prompts(trip: Trip):
    """Write art/prompts/<NN>-<k>-prompt.txt = shared style prompt + this spot's scene notes."""
    itin = trip.itinerary
    style = open(os.path.join(ART_SKILL, "style_prompt.txt"), encoding="utf-8").read().strip()
    out = trip.p("art", "prompts"); os.makedirs(out, exist_ok=True)
    manifest = {"asset_type": "isometric miniature illustration PNG", "expected_count": 0, "style_reference": itin.get("art", {}).get("style_reference", ""), "assets": []}
    for i, (day, h) in enumerate(landmarks(itin), 1):
        scene = h.get("scene") or f"{itin.get('city_zh', '')}{h['t']}。{h['c']}"
        text = f"{style}\n\n【本张地点与画面要点】\n{scene}\n"
        name = f"{i:02d}-{h['k']}"
        open(os.path.join(out, name + "-prompt.txt"), "w", encoding="utf-8").write(text)
        manifest["assets"].append({"day": day, "k": h["k"], "name": h["t"], "image": f"inbox/{name}.png", "prompt": f"prompts/{name}-prompt.txt", "scene": scene, "status": "todo"})
    manifest["expected_count"] = len(manifest["assets"])
    json.dump(manifest, open(trip.p("art", "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("prompts:", manifest["expected_count"], "->", out)


def _norm(s):
    return re.sub(r"[\s·・\-_]+", "", unicodedata.normalize("NFKC", s)).lower()


def ingest(trip: Trip, inbox):
    """Match images in `inbox` to landmarks by key (nanputuo), number (01-...) or Chinese name (南普陀寺)."""
    items = landmarks(trip.itinerary)
    files = [f for f in os.listdir(inbox) if f.lower().endswith((".png", ".webp", ".jpg", ".jpeg"))]
    dst = trip.p("art", "inbox"); os.makedirs(dst, exist_ok=True)
    done, left = {}, []
    for f in files:
        stem = _norm(os.path.splitext(f)[0])
        hit = next((h for _, h in items if _norm(h["k"]) in stem or _norm(h["t"]) in stem), None)
        if hit is None:
            m = re.match(r"(\d{1,2})", stem)
            if m and 1 <= int(m.group(1)) <= len(items):
                hit = items[int(m.group(1)) - 1][1]
        if hit and hit["k"] not in done:
            ext = os.path.splitext(f)[1].lower()
            shutil.copy(os.path.join(inbox, f), os.path.join(dst, hit["k"] + ext)); done[hit["k"]] = f
        else:
            left.append(f)
    missing = [h["k"] for _, h in items if h["k"] not in done]
    print("ingested", len(done), "unmatched files", left, "missing landmarks", missing)
    return done, missing


def post(trip: Trip, width=960, quality=84, pad=12):
    """Trim to the visible model, clear RGB under transparent pixels (avoids dark halos), save webp."""
    from PIL import Image
    src = trip.p("art", "inbox"); out = os.path.join(trip.site, "art"); os.makedirs(out, exist_ok=True)
    keys = {h["k"] for _, h in landmarks(trip.itinerary)}
    for f in sorted(os.listdir(src)):
        k, ext = os.path.splitext(f)
        if k not in keys: continue
        im = Image.open(os.path.join(src, f)).convert("RGBA")
        a = im.getchannel("A")
        box = a.point(lambda v: 255 if v > 10 else 0).getbbox() or (0, 0, im.width, im.height)
        box = (max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad))
        im = im.crop(box)
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y][3] == 0: px[x, y] = (0, 0, 0, 0)
        im.thumbnail((width, width), Image.LANCZOS)
        im.save(os.path.join(out, k + ".webp"), "WEBP", quality=quality, method=6)
        print("art", k, im.size)


def qc(trip: Trip, page_bg=None):
    """Checks per image: has alpha, clean transparent margins, no dark halo on the page background."""
    from PIL import Image
    bg = page_bg or (232, 240, 240)
    res = []
    for _, h in landmarks(trip.itinerary):
        path = os.path.join(trip.site, "art", h["k"] + ".webp")
        if not os.path.exists(path):
            res.append({"k": h["k"], "ok": False, "why": "missing"}); continue
        im = Image.open(path).convert("RGBA"); a = im.getchannel("A")
        has_alpha = a.getextrema()[0] < 255
        top = max(a.crop((0, 0, im.width, 2)).getdata())
        comp = Image.new("RGBA", im.size, bg + (255,)); comp.alpha_composite(im)
        edge = [comp.getpixel((x, 2)) for x in range(0, im.width, 8)] + [comp.getpixel((2, y)) for y in range(0, im.height, 8)]
        dark = sum(1 for p in edge if sum(p[:3]) < sum(bg) - 90)
        ok = has_alpha and top < 20 and dark == 0
        res.append({"k": h["k"], "ok": ok, "has_alpha": has_alpha, "top_margin_max_alpha": top, "dark_edge_px": dark, "size": im.size})
    bad = [r for r in res if not r["ok"]]
    print(json.dumps(res, ensure_ascii=False, indent=1)); print("art qc:", len(res) - len(bad), "ok,", len(bad), "need attention")
    return res


def gallery(trip: Trip):
    """art/review.html: grid with white / map / grey backgrounds to inspect halos before approving."""
    items = landmarks(trip.itinerary)
    cards = "".join(f'<article><div class="pv"><img src="../site/art/{h["k"]}.webp" alt=""></div><p><b>{d} · {h["t"]}</b><br><small>{h["k"]}</small></p></article>' for d, h in items)
    html = f"""<!DOCTYPE html><meta charset="utf-8"><title>Art review</title>
<style>body{{font:14px -apple-system,"PingFang SC",sans-serif;color:#2e4a4a;margin:32px;--pv:#fff}}.g{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}
article{{border:1px solid #dbe4de;border-radius:12px;overflow:hidden}}.pv{{aspect-ratio:3/2;background:var(--pv);display:grid;place-items:center;padding:10px}}
.pv img{{max-width:100%;max-height:100%}}p{{margin:10px 14px}}button{{margin-right:8px}}</style>
<p><button onclick="document.body.style.setProperty('--pv','#fff')">白底</button><button onclick="document.body.style.setProperty('--pv','#E8F0F0')">地图底</button><button onclick="document.body.style.setProperty('--pv','#d9dedc')">浅灰底</button></p>
<div class="g">{cards}</div>"""
    out = trip.p("art", "review.html"); os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(html); print("gallery", out)

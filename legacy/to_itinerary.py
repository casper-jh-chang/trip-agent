"""One-off: convert the hand-built Xiamen data (legacy/scripts/gen_page2.py + data/*.json) into
examples/xiamen-2026/trip/itinerary.json, the format every skill now reads."""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(R, "legacy/scripts/gen_page2.py"), encoding="utf-8").read()
ns = {}
def pin(n, t, lon, lat, side="r"): return {"n": n, "t": t, "lon": lon, "lat": lat, "side": side}
ns["pin"] = pin
exec(src[src.index("DAYS = ["):src.index("for d in DAYS:\n    d[\"frame\"]")], ns)
exec(src[src.index("LABELS = "):src.index("ISLAND = ")], ns)
exec(src[src.index("HL = {"):src.index("INFO = json.load")], ns)
DAYS, LABELS, HL = ns["DAYS"], ns["LABELS"], ns["HL"]
INFO = json.load(open(os.path.join(R, "legacy/data/pininfo.json"), encoding="utf-8"))
CARDS = json.load(open(os.path.join(R, "legacy/data/spotcards.json"), encoding="utf-8"))
MAN = json.load(open(sys.argv[1], encoding="utf-8")) if len(sys.argv) > 1 else {"assets": []}
SCENE = {a["name"]: a["scene"] for a in MAN["assets"]}
FR = {1: (118.0785, 24.4315, 118.0960, 24.4470), 2: (118.1130, 24.4210, 118.1700, 24.4570), 3: (118.0645, 24.4555, 118.0905, 24.4800),
      4: (118.0495, 24.4385, 118.0800, 24.4815), 5: (118.1220, 24.5120, 118.1860, 24.5500)}
for d in DAYS:
    for p in d["pins"]:
        p["info"] = INFO[f"{d['day']}-{p['n']}"]
    d["frame_ll"] = list(FR[d["day"]])
    d["hl"] = []
    for k, t, c, p in HL[d["day"]]:
        name = {"林海线 · 万石沧海": "林海线·万石沧海"}.get(t, t)
        d["hl"].append({"k": k, "t": t, "c": c, "pin": p, "card": CARDS[k], **({"scene": SCENE[name]} if name in SCENE else {})})
itin = {
    "slug": "xiamen-2026", "city_zh": "厦门", "city_en": "XIAMEN", "title_zh": "厦门 · 五日路书", "page_title": "厦门五日路书",
    "date_line": "2026.12.25 — 12.29 · 济南往返", "cover_sub": "Xiamen · 五天总览", "center": [118.0894, 24.4798],
    "map": {"theme": "copper_patina", "bbox": [117.99, 24.412, 118.285, 24.600], "fetch_bbox": [118.035, 24.418, 118.212, 24.566],
            "overview": [118.040, 24.418, 118.212, 24.570], "overrun": {"bottom": True},
            "labels": [[t, lo, la] for t, lo, la in LABELS]},
    "routes": {"via": [[5, 3, 4, 1]], "ferry": [[4, 1, 2], [4, 7, 8]]},
    "days": DAYS,
    "summary": {"budget_title": "每人预算（估算）", "budget": [
        ["机票 济南 ⇄ 厦门", "携程 12-01：12/25、12/29 经济舱直飞各 ¥530 起，会变", "¥1,060 起"],
        ["住宿 4 晚", "亚朵见野 ¥570×2 + 费尔蒙 ¥1,133×2，按 12/25 价格两人平摊", "¥1,700 起"],
        ["餐饮", "小吃为主，人均 11–84 元一顿", "约 ¥900"], ["市内交通", "打车为主", "约 ¥300"],
        ["鼓浪屿船票", "往返", "¥35"], ["咖啡和酒吧", "32HOW 人均 75，甘单人均 141", "约 ¥400"]],
        "total": "约 ¥4,400",
        "checklist": ["12/14 09:00 抢鼓浪屿船票（「屿见厦门」）", "南普陀实名预约（12/25）；厦大提前 3 天摇号", "12/24 打电话：無用酒屋、off work", "带防风外套，入住先试空调制热"]},
    "notes": {"day_foot": "营业时间和人均来自大众点评（2026-12-01 查询）；车程为估算。", "art_credit": "由 ChatGPT 图像生成"},
    "art": {"style_reference": "yanwu-viewing-platform-v6-isometric.png", "backend": "manual"},
}
out = os.path.join(R, "examples/xiamen-2026/trip/itinerary.json")
os.makedirs(os.path.dirname(out), exist_ok=True)
json.dump(itin, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", out, sum(len(d["pins"]) for d in DAYS), "pins", sum(len(d["hl"]) for d in DAYS), "landmarks", len(SCENE), "scenes")

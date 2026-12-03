"""Search criteria (R-P9): the traveller's preferences translated into how each category is searched and judged."""
import json
import os
import sys
import time

from .trip import Trip

DEFAULTS = {
    "D1": "R-D6：入选必须小红书真实推荐 + 大众点评核实在营业",
    "D2": "R-D5：识别营销帖",
    "D3": "R-D11：小众店不因样本少被静默排除",
    "D4": "R-D13：本地特色信号任两项成立",
    "D5": "R-D14：网红加减分表与一票否决",
    "D6": "R-P8：core / near / far 三层候选",
    "D7": "R-H4：酒店至少 2 个片区，位置优先 / 舒适优先两套方案",
    "D8": "R-P7：不是第一次来时每天最多 1 个标志性景点",
    "D9": "R-H1：用户指定的酒店只核实，不再海选",
}
# R-D14
HYPE = {"meal": {"none": -2, "some": -1, "high": 1}, "sight": {"none": -1, "some": 0, "high": 2},
        "bar": {"none": 0, "some": 0, "high": 1}, "cafe": {"none": 0, "some": 0, "high": 1},
        "snack": {"none": 0, "some": 0, "high": 1}, "street": {"none": 0, "some": 0, "high": 1}}
PHOTO_LABEL = {"none": "不需要出片", "some": "顺手拍", "high": "专程出片"}
CATEGORY_TITLE = {"sight": "景点", "meal": "正餐", "snack": "小吃甜品", "bar": "酒吧", "cafe": "咖啡馆", "hotel": "酒店"}
PLATFORM = {"xiaohongshu": "小红书", "diandian": "点点", "dianping": "大众点评", "ctrip": "携程"}
FLOW_DROP = ["排队或客流不可接受", "差评集中在出品", "已歇业", "商家投放"]
HYPE_TERMS = ["网红", "打卡"]


DICT_FIELDS = ("food", "bar", "lodging", "limits", "budget", "dates", "party", "visit")
LIST_FIELDS = ("destination", "style", "must", "exclude", "exclude_kind", "assumptions")


def _name(x):
    return str(x.get("name", "")) if isinstance(x, dict) else str(x)


def _clean(prefs):
    """Preferences with every field the draft reads in the expected shape; hand-edited nulls become empty."""
    p = dict(prefs) if isinstance(prefs, dict) else {}
    for k in DICT_FIELDS:
        p[k] = p[k] if isinstance(p.get(k), dict) else {}
    for k in LIST_FIELDS:
        p[k] = [x for x in p[k] if x not in (None, "")] if isinstance(p.get(k), list) else []
    p["lodging"]["fixed_hotels"] = [n for n in map(_name, p["lodging"].get("fixed_hotels") or []) if n]
    return p


def _answered_preference_sources(prefs):
    food, bar, lodging, limits = (prefs.get(k) or {} for k in ("food", "bar", "lodging", "limits"))
    fields = {
        "P1": prefs.get("visit") and f"preferences.visit：{json.dumps(prefs['visit'], ensure_ascii=False)}",
        "P2": prefs["must"] and f"preferences.must：{'、'.join(map(str, prefs['must']))}",
        "P3": prefs["exclude"] and f"preferences.exclude：{'、'.join(map(str, prefs['exclude']))}",
        "P4": (prefs["style"] or limits) and f"preferences.style：{', '.join(map(str, prefs['style']))}；pace：{prefs.get('pace', '')}；limits.walk_km：{limits.get('walk_km', '')}",
        "P5": food and f"preferences.food：排队 {food.get('queue_ok', '')}，咖啡 {food.get('coffee', '')}；budget.meals：{(prefs.get('budget') or {}).get('meals', '')}",
        "P6": bar.get("drinks") and f"preferences.bar：{', '.join(map(str, bar.get('types') or []))}；{bar.get('vibe', '')}",
        "P7": lodging and f"preferences.lodging：{json.dumps(lodging, ensure_ascii=False)}",
        "P8": prefs["dates"] and f"preferences.dates：{prefs['dates'].get('start', '')}–{prefs['dates'].get('end', '')}；party：{json.dumps(prefs['party'], ensure_ascii=False)}",
        "P9": prefs.get("photo_need") in PHOTO_LABEL and f"preferences.photo_need：{prefs['photo_need']}",
    }
    return {k: v for k, v in fields.items() if v}


def draft(trip: Trip):
    """Write criteria.json from preferences and the default rules. An existing file is returned unchanged."""
    if os.path.exists(trip.p("criteria.json")):
        return trip.load("criteria.json")
    prefs = _clean(trip.load("preferences.json", default={}))
    itin = trip.load("itinerary.json", default={})
    itin = itin if isinstance(itin, dict) else {}
    sources = {**_answered_preference_sources(prefs), **DEFAULTS}
    has = lambda *ids: [i for i in ids if i in sources]
    proposals, questions = {}, []
    city = str((prefs["destination"] or [itin.get("city_zh") or ""])[0])
    if not city:
        questions.append("目的地是哪里？（偏好里还没有，搜索词先用 <城市> 占位）")
        city = "<城市>"
    if not prefs["visit"]:
        proposals["A3"] = "按第一次来处理（用户没说是不是第一次来）"
        questions.append("是不是第一次来？上次去过哪些地方？（影响每天安排几个标志性景点）")

    photo = prefs.get("photo_need")
    if photo in HYPE["meal"]:
        photo_need = {"value": photo, "status": "answered", "from": ["P9"]}
    else:
        proposals["A1"] = "出片需求按「顺手拍」处理（用户没说）"
        questions.append("这次要不要专程出片？（影响正餐和景点的网红分）")
        photo_need = {"value": "some", "status": "assumed", "why": "用户没说要不要出片", "from": ["A1"]}
    pv = photo_need["value"]

    def hype(cat):
        return {"signal": f"网红（{CATEGORY_TITLE.get(cat, cat)} · {PHOTO_LABEL[pv]}）", "points": HYPE[cat][pv], "from": ["D5"] + photo_need["from"]}

    repeat = prefs["visit"].get("first_time") is False
    cats = {
        "sight": {
            "goal": "不是第一次来：少标志性景点，多生活场景、近郊和值得专程的远郊" if repeat else "核心、近郊、远郊三层都有候选",
            "queries": {"xiaohongshu": [f"{city} 本地人 周末去哪", f"{city} 小众 citywalk", f"{city} 周边 一日游"]},
            "coverage": [{"rule": "core：离住宿（未定酒店时按主片区中心）≤5 公里，≥1 个", "from": ["D6"]},
                         {"rule": "near：单程 ≤1 小时，≥1 个", "from": ["D6"]},
                         {"rule": "far：单程 ≤1.5 小时可一日往返，≥1 个，附车程、门票、营业时间、双源口碑", "from": ["D6"]}]
                        + ([{"rule": "每天最多 1 个标志性景点", "from": has("P1") + ["D8"]}] if repeat else []),
            "hard": [{"rule": "不在 exclude 里（按地点粒度，不连带整片街区）", "from": has("P3") or ["D6"]}],
            "score": [hype("sight"), {"signal": "纯人造布景、差评集中在不值票价", "points": -2, "from": ["D5"]}],
            "not_criteria": [{"what": "没查就认定用户不会感兴趣", "why": "会漏掉用户其实值得专程去的地方，比如远郊的新景区", "from": ["D6"]}],
        },
        "meal": {
            "goal": "每顿午饭、晚饭至少 1 个本地特色候选",
            "queries": {"xiaohongshu": [f"{city} 本地人 私藏 饭店", f"{city} 老店"],
                        "diandian": [f"{city} <片区> 本地人常去的饭店，排除商家投放和探店广告（同一对话追问一轮）"],
                        "dianping": ["分类榜（只用来发现候选，不用来排序）"]},
            "coverage": [{"rule": "每个午饭、晚饭位（slot）≥1 个 local_specialty 候选", "from": ["D4"]}],
            "hard": [{"rule": "双源核实、在营业", "from": ["D1"]}]
                    + ([{"rule": f"排队 ≤{prefs['food']['queue_ok']}（或可取号）", "from": ["P5"]}] if prefs["food"].get("queue_ok") else []),
            "local_specialty_signals": {"rule": "六个信号任两项成立；老字号算一项但不是必需", "from": ["D4"]},
            "score": [{"signal": "本地特色（命中的信号数）", "points": "每项 +1", "from": ["D4"]},
                      {"signal": "连锁 / 快餐", "points": -2, "note": "只能做备选，入选时路书写「连锁」", "from": ["D4"]},
                      hype("meal")],
            "veto": [{"rule": "已歇业；商家投放；差评集中在不好吃", "from": ["D5"]}],
            "not_criteria": [{"what": "点评榜单排名、评价数量", "why": "偏向连锁和大众店", "terms": ["榜单", "评价数"], "from": ["D4"]}],
        },
        "snack": {
            "goal": "顺路吃的小吃甜品，跟着当天片区走",
            "queries": {"xiaohongshu": [f"{city} <片区> 小吃 本地人", f"{city} 甜品 私藏"]},
            "score": [{"signal": "本地特色", "points": "每项 +1", "from": ["D4"]}, hype("snack")],
            "drop_reasons_allowed": FLOW_DROP,
            "not_criteria": [{"what": "网红店", "why": "小吃甜品的网红只是流量问题", "terms": HYPE_TERMS, "from": ["D5"]}],
        },
    }
    bar = prefs["bar"]
    if bar.get("drinks"):
        cats["bar"] = {
            "goal": f"{'、'.join(map(str, bar.get('types') or [])) or '酒吧'}；{bar.get('vibe') or ''}",
            "queries": {"xiaohongshu": [f"{city} {w}" for w in ("鸡尾酒", "清吧", "精酿", "小酒馆", "taproom", "威士忌吧")] + [f"{city} 私藏 清吧 合集（正文没店名就看图）"],
                        "diandian": ["每个品类词开一个新对话，同一对话至少追问一轮"]},
            "coverage": [{"rule": "至少 3 组品类同义词都搜过", "from": ["D5"]}],
            "hard": [{"rule": "双源核实、在营业", "from": ["D1"]}],
            "score": [{"signal": "对口品类", "points": 2, "from": ["P6"]}, hype("bar"),
                      {"signal": "评价少但评分 ≥4.5", "points": 0, "note": "保留，risks 写评价样本少", "from": ["D3"]}],
            "drop_reasons_allowed": FLOW_DROP + ["强制低消"],
            "not_criteria": [{"what": "网红打卡店", "why": "网红不等于不好，按这个排会误伤口碑好的店", "terms": HYPE_TERMS, "from": ["D5"]},
                             {"what": "只搜一个品类词", "why": "同一类店名目很多（鸡尾酒、精酿、清吧），只搜一个词会漏", "from": ["D5"]}],
        }
    if prefs["food"].get("coffee"):
        cats["cafe"] = {
            "goal": "顺路的咖啡馆",
            "queries": {"xiaohongshu": [f"{city} <片区> 咖啡 本地人"]},
            "hard": [{"rule": "双源核实、在营业", "from": ["D1"]}],
            "score": [hype("cafe")],
            "drop_reasons_allowed": FLOW_DROP,
            "not_criteria": [{"what": "网红店", "why": "咖啡馆的网红只是流量问题", "terms": HYPE_TERMS, "from": ["D5"]}],
        }
    lodging = prefs["lodging"]
    if lodging["fixed_hotels"]:
        cats["hotel"] = {"goal": "核实用户指定的酒店", "seed": {"names": list(lodging["fixed_hotels"]), "why": "用户指定", "from": ["P7", "D9"]}}
    else:
        hotel = {
            "goal": f"住宿要求：{json.dumps({k: lodging.get(k) for k in ('budget_per_night', 'must_have', 'switch_ok') if lodging.get(k) is not None}, ensure_ascii=False)}；交通方便即可，不必贴着景点",
            "queries": {"ctrip": [f"{city} 全城（桌面版详情页，用行程真实日期）"], "xiaohongshu": [f"{city} 住哪里 <片区>", "<酒店名> 隔音 / 避雷"]},
            "coverage": [{"rule": "短名单 ≥2 个片区，至少 1 个非核心片区", "from": ["D7"]},
                         {"rule": "两套方案：位置优先、舒适优先", "from": ["D7"]}],
            "hard": [],
            "not_criteria": [{"what": "离景点近 / 老城几公里内", "why": "用户没要求时不是硬条件", "terms": ["离景点", "公里内"], "from": ["D7"]}],
        }
        if "near_metro" in (lodging.get("must_have") if isinstance(lodging.get("must_have"), list) else []):
            proposals["A2"] = "「近地铁」定义为步行到地铁站 ≤10 分钟（用户没给具体数字）"
            questions.append("「近地铁」按步行 ≤10 分钟可以吗？")
            hotel["hard"].append({"rule": "步行到地铁站 ≤10 分钟", "from": ["A2"]})
        cats["hotel"] = hotel
    if prefs["must"]:
        cats["sight"]["coverage"].append({"rule": f"必去：{'、'.join(map(str, prefs['must']))}", "from": ["P2"]})

    kinds = {e.get("name"): e.get("kind") for e in prefs["exclude_kind"] if isinstance(e, dict)}
    data = {
        "trip": itin.get("slug") or os.path.basename(os.path.abspath(trip.root)),
        "version": 1, "confirmed": False, "sources": sources, "proposals": proposals,
        "global": {
            "query_excludes": {"terms": ["商家投放", "探店广告", "软文"], "from": ["D2"]},
            "query_never": {"terms": ["网红", "打卡", "太商业", "离景点近"], "why": "agent 自己的审美或便利判断，用户没要求", "from": ["D5", "D7"]},
            "verify": {"rule": "keep 必须小红书真实推荐 + 点评在营业，带查询日期", "from": ["D1"]},
            "photo_need": photo_need,
            "exclude": [{"name": str(x), "kind": "district" if kinds.get(x) == "district" else "place", "from": has("P3") or ["D6"]} for x in prefs["exclude"]],
            "shortlist_view": {"rule": "给结论前列出每类的筛选清单：入选、备选、被排除，各带 score_breakdown 和理由", "from": ["D5"]},
        },
        "categories": cats,
        "open_questions": questions,
    }
    trip.save("criteria.json", data)
    return data


def unresolved_refs(c):
    known = set(c.get("sources") or {}) | set(c.get("proposals") or {})
    found = []

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == "from" and isinstance(v, list):
                    found.extend(i for i in v if i not in known)
                else:
                    walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk({k: v for k, v in c.items() if k not in ("sources", "proposals")})
    return sorted(set(found))


def _label(ids):
    kinds = []
    if any(i[0] in "PU" for i in ids): kinds.append("你说的")
    if any(i[0] == "D" for i in ids): kinds.append("默认规则")
    if any(i[0] == "A" for i in ids): kinds.append("**我的提议，待确认**")
    return "；".join(kinds)


def render_data(c):
    out = [f"# {c.get('trip', '')} · 搜索标准", "",
           "> 每条标准后面写着来源：**你说的**（偏好问卷或你的原话）、**默认规则**（`docs/RULES.md`）、**我的提议**（你没说、我替你定的，需要你确认）。", ""]
    qs = c.get("open_questions") or []
    props = c.get("proposals") or {}
    if qs or props:
        out += [f"## 先确认这 {len(qs)} 件事" if qs else "## 先确认", ""]
        out += [f"{n}. {q}" for n, q in enumerate(qs, 1)]
        if props:
            out += ["", "我的提议：", ""] + [f"- {v}" for v in props.values()]
        out.append("")
    g = c.get("global") or {}
    out += ["## 所有品类通用", ""]
    if g.get("query_excludes"):
        out.append(f"- 搜索时只排除：{'、'.join(g['query_excludes']['terms'])}。（{_label(g['query_excludes']['from'])}）")
    if g.get("query_never"):
        out.append(f"- 不会用这些词当排除条件：{'、'.join(g['query_never']['terms'])}。（{_label(g['query_never']['from'])}）")
    if g.get("verify"):
        out.append(f"- {g['verify']['rule']}。（{_label(g['verify']['from'])}）")
    if g.get("photo_need"):
        pn = g["photo_need"]
        out.append(f"- 出片需求：{PHOTO_LABEL[pn['value']]}{'（还没问过）' if pn['status'] == 'assumed' else ''}。（{_label(pn['from'])}）")
    for kind, title in (("place", "不去（按一个地点排除，不连带周边）"), ("district", "不去（整片街区）")):
        es = [e for e in g.get("exclude", []) if e["kind"] == kind]
        if es:
            names = "、".join(e["name"] + (f"（{e['note']}）" if e.get("note") else "") for e in es)
            out.append(f"- {title}：{names}。（{_label(sorted({i for e in es for i in e['from']}))}）")
    if g.get("shortlist_view"):
        out.append(f"- {g['shortlist_view']['rule']}。（{_label(g['shortlist_view']['from'])}）")
    out.append("")
    for k, cat in (c.get("categories") or {}).items():
        out += [f"## {CATEGORY_TITLE.get(k, k)}", "", f"**目标**：{cat['goal']}", "", "| 标准 | 来源 |", "|---|---|"]
        for key, title in (("coverage", "覆盖"), ("hard", "硬条件"), ("veto", "直接排除")):
            out += [f"| {title}：{r['rule']} | {_label(r['from'])} |" for r in cat.get(key, [])]
        if cat.get("local_specialty_signals"):
            out.append(f"| 本地特色：{cat['local_specialty_signals']['rule']} | {_label(cat['local_specialty_signals']['from'])} |")
        for s in cat.get("score", []):
            pts = s["points"] if isinstance(s["points"], str) else f"{s['points']:+g}"
            out.append(f"| 计分：{s['signal']} {pts}{'（' + s['note'] + '）' if s.get('note') else ''} | {_label(s['from'])} |")
        if cat.get("seed"):
            out.append(f"| 一定核实：{'、'.join(cat['seed']['names'])}（{cat['seed']['why']}） | {_label(cat['seed']['from'])} |")
        if cat.get("drop_reasons_allowed"):
            out.append(f"| 只因这些理由排除：{'、'.join(cat['drop_reasons_allowed'])} | 默认规则 |")
        out.append("")
        if cat.get("queries"):
            out.append("搜索词：" + "；".join(f"{PLATFORM.get(p, p)}：{'、'.join(q)}" for p, q in cat["queries"].items()))
            out.append("")
        if cat.get("not_criteria"):
            out.append("**我不会用的标准**：" + "；".join(f"{n['what']}（{n['why']}）" for n in cat["not_criteria"]))
            out.append("")
    if c.get("sources"):
        out += ["## 来源", ""] + [f"- {k}：{v}" for k, v in c["sources"].items()]
    return "\n".join(out).rstrip() + "\n"


def render(trip: Trip):
    md = render_data(trip.load("criteria.json"))
    with open(trip.p("criteria.md"), "w", encoding="utf-8") as f:
        f.write(md)
    print("criteria.md written:", trip.p("criteria.md"))
    return md


def confirm(trip: Trip):
    c = trip.load("criteria.json")
    if c.get("open_questions"):
        sys.exit("criteria not confirmed: answer these first, then remove them from open_questions:\n- " + "\n- ".join(c["open_questions"]))
    bad = unresolved_refs(c)
    if bad:
        sys.exit(f"criteria not confirmed: unknown source ids {bad}")
    c["confirmed"], c["confirmed_at"] = True, time.strftime("%Y-%m-%d")
    trip.save("criteria.json", c)
    render(trip)
    print("criteria confirmed")
    return c

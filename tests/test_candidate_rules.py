"""Guards against the Jinan run's candidate-pool mistakes (docs/design/CHANGES-2026-12.md §7, cases 1-8):
the agent judged for the traveller before showing what it filtered out.
"""
from conftest import JINAN, load, save
from tripkit import validate
from tripkit.trip import Trip


def warns(path):
    errs, ws = validate.check(Trip(path))
    assert errs == []
    return ws


def fired(path, rule):
    return [w for w in warns(path) if f"[{rule}]" in w]


def edit(path, name, fn):
    data = load(path, name); fn(data); save(path, name, data)


def place(name, category, verdict="keep", **kw):
    return {"name": name, "type": category, "category": category, "verdict": verdict, "reason": kw.pop("reason", "测试"), **kw}


# §7 case 1 · T13 / R-P7
def test_repeat_visit_with_two_landmarks_in_a_day_warns(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "preferences.json", lambda p: p.update(visit={"first_time": False, "seen": ["趵突泉"]}))
    def two_landmarks(it):
        for p in it["days"][0]["pins"][:2]:
            p["kind"] = "landmark"
    edit(t, "itinerary.json", two_landmarks)
    assert any("day 1" in w for w in fired(t, "R-P7"))


def test_repeat_visit_with_one_landmark_a_day_is_fine(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "preferences.json", lambda p: p.update(visit={"first_time": False}, photo_need="some"))
    edit(t, "itinerary.json", lambda it: it["days"][0]["pins"][0].update(kind="landmark"))
    assert not fired(t, "R-P7")


def test_hl_entries_count_as_landmarks(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "preferences.json", lambda p: p.update(visit={"first_time": False}, photo_need="some"))
    card = {"time": "1h", "en": "x", "p": ["x"], "see": ["x"], "facts": [["k", "v"]]}
    edit(t, "itinerary.json", lambda it: it["days"][1].update(hl=[{"k": k, "t": k, "c": "x", "pin": n, "card": card} for k, n in (("a", 1), ("b", 2))]))
    assert any("day 2" in w for w in fired(t, "R-P7"))


# §7 case 2 · R-P7
def test_unanswered_visit_and_photo_need_warn_unless_assumed(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "preferences.json", lambda p: (p.pop("visit", None), p.pop("photo_need", None), p.update(assumptions=[])))
    msgs = " ".join(fired(t, "R-P7"))
    assert "visit" in msgs and "photo_need" in msgs
    edit(t, "preferences.json", lambda p: p.update(assumptions=["没问是否第一次来，按第一次来排", "没问出片需求，按顺手拍处理"]))
    assert not fired(t, "R-P7")


# §7 case 3 + 6 · R-D14
def test_photo_trip_must_not_drop_a_restaurant_for_being_hyped(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "preferences.json", lambda p: p.update(photo_need="high"))
    edit(t, "research.json", lambda r: r["places"].append(place("某网红餐厅", "meal", "drop", reason="网红店，排除")))
    assert any("某网红餐厅" in w for w in fired(t, "R-D14"))


def test_without_photo_need_a_hyped_restaurant_may_be_dropped(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "preferences.json", lambda p: p.update(photo_need="none"))
    edit(t, "research.json", lambda r: r["places"].append(place("某网红餐厅", "meal", "drop", reason="网红店，好看不好吃")))
    assert not any("某网红餐厅" in w for w in fired(t, "R-D14"))


def test_a_bar_is_never_dropped_just_for_being_hyped(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "preferences.json", lambda p: p.update(photo_need="none"))
    edit(t, "research.json", lambda r: r["places"].append(place("某网红酒吧", "bar", "drop", reason="网红打卡店")))
    assert any("某网红酒吧" in w for w in fired(t, "R-D14"))


def test_a_bar_dropped_for_its_drinks_is_fine(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "research.json", lambda r: r["places"].append(place("某酒吧", "bar", "drop", reason="差评集中在不好喝")))
    assert not any("某酒吧" in w for w in fired(t, "R-D14"))


def test_category_is_inferred_from_type_when_missing(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "research.json", lambda r: r["places"].append({"name": "某精酿", "type": "精酿酒吧", "verdict": "drop", "reason": "太网红"}))
    assert any("某精酿" in w for w in fired(t, "R-D14"))


# §7 case 4 · T14 / R-P8
def test_missing_far_tier_warns(copy_trip):
    t = copy_trip(JINAN)
    def tiers(r):
        r["places"] += [place("老城景点", "sight", tier="core"), place("近郊景点", "sight", tier="near")]
    edit(t, "research.json", tiers)
    assert any("far" in w for w in fired(t, "R-P8"))


def test_missing_far_tier_explained_in_roadbook_is_fine(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "research.json", lambda r: r["places"].extend([place("老城景点", "sight", tier="core"), place("近郊景点", "sight", tier="near")]))
    open(f"{t}/roadbook.md", "a", encoding="utf-8").write("\n- 远郊：这层没有，原因是一日往返都超过 1.5 小时。\n")
    assert not fired(t, "R-P8")


def test_research_without_any_tier_warns(copy_trip):
    assert fired(copy_trip(JINAN), "R-P8")


# §7 case 5 · T10 / R-D13
def test_meal_slot_with_only_chains_warns(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "research.json", lambda r: r["places"].extend([
        place("连锁面馆", "meal", chain=True, local_specialty=False, slot={"day": 2, "meal": "lunch"}),
        place("本地老店", "meal", local_specialty=True, slot={"day": 2, "meal": "dinner"}),
    ]))
    msgs = fired(t, "R-D13")
    assert any("day 2 lunch" in w for w in msgs) and not any("day 2 dinner" in w for w in msgs)


def test_chain_kept_but_not_marked_in_roadbook_warns(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "research.json", lambda r: [p.update(chain=True) for p in r["places"] if p["name"].startswith("亮亮面馆")])
    assert any("亮亮面馆" in w for w in fired(t, "R-D13"))
    text = open(f"{t}/roadbook.md", encoding="utf-8").read().replace("亮亮面馆", "亮亮面馆（连锁）", 1)
    open(f"{t}/roadbook.md", "w", encoding="utf-8").write(text)
    assert not any("亮亮面馆" in w for w in fired(t, "R-D13"))


def test_jinan_small_sample_drops_are_flagged():
    names = " ".join(w for w in warns(JINAN) if "[R-D11]" in w)
    assert "Line" in names and "小公园 Taproom" in names


def test_few_reviews_but_high_score_drop_warns(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "research.json", lambda r: r["places"].append(place("小众店", "bar", "drop", reason="评价太少，无法判断", dianping={"score": 4.7, "reviews": 30})))
    assert any("小众店" in w for w in fired(t, "R-D11"))


# §7 case 7 + 8 · T12 / R-H4
def hotel(name, district, scheme, date="2026-12-01"):
    return {"name": name, "district": district, "scheme": scheme, "ctrip": {"score": 4.8, "count": 100, "price": 400}, "price_date": date}


def test_shortlist_in_one_district_warns(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "hotels.json", lambda h: h.update(shortlist=[hotel("A", "老城", "location_first"), hotel("B", "老城", "comfort_first")]))
    assert any("district" in w for w in fired(t, "R-H4"))


def test_shortlist_with_two_districts_and_both_schemes_is_fine(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "hotels.json", lambda h: h.update(shortlist=[hotel("A", "老城", "location_first"), hotel("B", "CBD", "comfort_first")]))
    assert not fired(t, "R-H4")


def test_shortlist_missing_a_scheme_warns(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "hotels.json", lambda h: h.update(shortlist=[hotel("A", "老城", "location_first"), hotel("B", "CBD", "location_first")]))
    assert any("comfort_first" in w for w in fired(t, "R-H4"))


def test_price_without_query_date_warns(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "hotels.json", lambda h: h.update(shortlist=[hotel("A", "老城", "location_first", None), hotel("B", "CBD", "comfort_first")]))
    assert any("A" in w and "price_date" in w for w in fired(t, "R-H4"))


def test_hotels_the_traveller_named_are_not_widened(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "hotels.json", lambda h: h.update(branch="fixed", shortlist=[hotel("A", "老城", "location_first")]))
    assert not fired(t, "R-H4")


# interrogate findings (2026-12-01): partial data must not crash validate, and rules must not misfire
def test_malformed_fields_do_not_crash_validate(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "preferences.json", lambda p: p.update(assumptions=None, visit="first"))
    edit(t, "research.json", lambda r: r["places"].extend([place("缺天", "meal", slot={"meal": "lunch"}), place("字符串天", "meal", slot={"day": "2", "meal": "lunch"})]))
    assert any("slot" in w for w in fired(t, "R-D13"))
    edit(t, "research.json", lambda r: r.update(places=None))
    warns(t)


def test_a_dropped_local_place_does_not_cover_the_slot(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "research.json", lambda r: r["places"].extend([
        place("本地老店", "meal", "drop", local_specialty=True, slot={"day": 1, "meal": "dinner"}),
        place("连锁店", "meal", chain=True, slot={"day": 1, "meal": "dinner"}),
    ]))
    assert any("day 1 dinner" in w for w in fired(t, "R-D13"))


def test_barbecue_is_a_meal_not_a_bar(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "research.json", lambda r: r["places"].append({"name": "烤X", "type": "Korean barbecue", "verdict": "drop", "reason": "网红打卡店"}))
    assert not any("烤X" in w for w in fired(t, "R-D14"))


def test_bar_dropped_for_crowds_or_drinks_is_fine_even_if_hyped(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "research.json", lambda r: r["places"].extend([
        place("挤酒吧", "bar", "drop", reason="网红店，周末排队两小时、客流太大"),
        place("难喝酒吧", "bar", "drop", reason="不是网红店，差评集中在不好喝"),
    ]))
    assert not fired(t, "R-D14")


def test_hotels_named_in_preferences_are_not_widened(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "preferences.json", lambda p: p["lodging"].update(fixed_hotels=["某酒店"]))
    edit(t, "hotels.json", lambda h: h.pop("branch", None))
    assert not fired(t, "R-H4")


def test_closed_small_shop_may_be_dropped(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "research.json", lambda r: r["places"].append(place("小馆X", "meal", "drop", reason="已歇业", dianping={"score": 4.8, "reviews": 20})))
    assert not any("小馆X" in w for w in fired(t, "R-D11"))


def test_a_snack_shop_is_treated_like_a_bar_for_hype(copy_trip):
    t = copy_trip(JINAN)
    edit(t, "research.json", lambda r: r["places"].extend([
        place("网红甜品", "snack", "drop", reason="网红打卡店"),
        place("难吃甜品", "snack", "drop", reason="网红店，差评集中在不好吃"),
    ]))
    msgs = fired(t, "R-D14")
    assert any("网红甜品" in w for w in msgs) and not any("难吃甜品" in w for w in msgs)

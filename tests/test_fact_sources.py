"""Guards against unsourced numbers in the roadbook (R-D3): TripStar priced Gulangyu at a ¥100 ticket (the island is
free; the ferry is what costs money), and nothing asked where the number came from. A ticket, opening-hours or price
fact with a number needs a source, or must say 待核实.
"""
from conftest import JINAN, XIAMEN, load, save
from tripkit import validate
from tripkit.trip import Trip


def facts_warnings(path):
    errs, warns = validate.check(Trip(path))
    assert errs == []
    return [w for w in warns if "[R-D3]" in w]


def set_info(t, day, n, title, rows):
    it = load(t, "itinerary.json")
    p = it["days"][day - 1]["pins"][n - 1]
    p["t"] = title; p["info"] = [p["info"][0], rows]
    save(t, "itinerary.json", it)


def test_unsourced_ticket_price_warns(copy_trip):
    t = copy_trip(JINAN)
    set_info(t, 4, 1, "鼓浪屿", [["门票", "100 元"]])
    assert any("鼓浪屿" in w and "门票" in w for w in facts_warnings(t))


def test_marked_unverified_is_fine(copy_trip):
    t = copy_trip(JINAN)
    set_info(t, 4, 1, "鼓浪屿", [["门票", "100 元（待核实）"]])
    assert not any("鼓浪屿" in w for w in facts_warnings(t))


def test_source_on_the_row_is_fine(copy_trip):
    t = copy_trip(JINAN)
    set_info(t, 4, 1, "鼓浪屿", [["船票", "往返 35 元", "屿见厦门小程序 2026-12-01"]])
    assert not any("鼓浪屿" in w for w in facts_warnings(t))


def test_place_listed_under_sources_in_the_roadbook_is_fine(copy_trip):
    t = copy_trip(JINAN)
    set_info(t, 4, 1, "鼓浪屿", [["门票", "100 元"]])
    open(f"{t}/roadbook.md", "a", encoding="utf-8").write("\n## 来源\n- [鼓浪屿管委会](https://example.org) 2026-12-01\n")
    assert not any("鼓浪屿" in w for w in facts_warnings(t))


def test_dianping_verified_shop_hours_are_fine():
    # 顺福烧烤 is in research.json with Dianping data, so "查询当天 16:00 开门" has a source
    assert not any("顺福烧烤" in w for w in facts_warnings(JINAN))


def test_free_entry_without_a_number_is_not_flagged(copy_trip):
    t = copy_trip(JINAN)
    set_info(t, 4, 1, "某公园", [["门票", "免费"]])
    assert not any("某公园" in w for w in facts_warnings(t))


def test_card_facts_are_checked_too(copy_trip):
    t = copy_trip(JINAN)
    card = {"time": "1h", "en": "x", "p": ["x"], "see": ["x"], "facts": [["门票", "60 元"]]}
    it = load(t, "itinerary.json")
    it["days"][3]["pins"][0]["t"] = "某炮台"
    it["days"][3]["hl"] = [{"k": "paotai", "t": "某炮台", "c": "x", "pin": 1, "card": card}]
    save(t, "itinerary.json", it)
    assert any("某炮台" in w and "card" in w for w in facts_warnings(t))


def test_jinan_sample_is_sourced():
    # 明水古城's hours and ticket are listed under 来源 (Ctrip attraction page); shops come from Dianping
    assert facts_warnings(JINAN) == []


def test_shops_named_in_the_value_and_linked_under_sources_are_fine(copy_trip):
    t = copy_trip(JINAN)
    set_info(t, 4, 1, "凤凰里", [["营业", "LA Cafe 08:00–22:00"]])
    open(f"{t}/roadbook.md", "a", encoding="utf-8").write("\n## 来源\n[LA Cafe](https://www.dianping.com/shop/x)\n")
    assert not any("凤凰里" in w for w in facts_warnings(t))

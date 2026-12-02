"""Guards against budgets that are only text (R-D17): Xiamen's total "约 ¥4,400" was typed by hand and nothing checked it
against the items; TripStar even wrote arithmetic like "30+54=84" into its numbers. Items carry a number, the page
shows them the same way as before, and the total is computed.
"""
import json
import re

from conftest import JINAN, XIAMEN, load, save
from tripkit import validate, web
from tripkit.budget import display_rows, total
from tripkit.trip import Trip

ITEMS = [
    {"item": "机票", "note": "携程 12-01", "amount": 1060, "approx": "from", "source": "携程 2026-12-01"},
    {"item": "餐饮", "note": "小吃为主", "amount": 900, "approx": "about"},
    {"item": "船票", "note": "往返", "amount": 35, "approx": "exact"},
]


def test_rows_read_like_before():
    assert display_rows(ITEMS) == [["机票", "携程 12-01", "¥1,060 起"], ["餐饮", "小吃为主", "约 ¥900"], ["船票", "往返", "¥35"]]


def test_total_is_computed_and_marked_approximate():
    assert total(ITEMS) == "约 ¥1,995 起"
    assert total([ITEMS[2]]) == "¥35"


def test_golden_example_is_structured_and_unchanged_on_the_page(copy_trip):
    t = copy_trip(XIAMEN)
    s = load(t, "itinerary.json")["summary"]
    assert all(isinstance(i, dict) and isinstance(i["amount"], (int, float)) for i in s["budget"])
    assert sum(i["amount"] for i in s["budget"]) == 4395
    assert not [w for w in validate.check(Trip(t))[1] if "[R-D17]" in w]


def test_page_shows_formatted_rows_and_computed_total(copy_trip):
    t = copy_trip(JINAN)
    it = load(t, "itinerary.json"); it["summary"]["budget"] = ITEMS; it["summary"]["total"] = ""; save(t, "itinerary.json", it)
    web.build(Trip(t))
    data = json.loads(re.search(r"const DATA = (\{.*?\});\n", open(f"{t}/site/index.html", encoding="utf-8").read(), re.S).group(1))
    assert data["summary"]["budget"][0] == ["机票", "携程 12-01", "¥1,060 起"]
    assert data["summary"]["total"] == "约 ¥1,995 起"


def test_text_amounts_warn(copy_trip):
    t = copy_trip(JINAN)
    it = load(t, "itinerary.json"); it["summary"]["budget"] = [["餐饮", "", "约 ¥900"]]; save(t, "itinerary.json", it)
    assert any("[R-D17]" in w and "text" in w for w in validate.check(Trip(t))[1])


def test_hand_written_total_that_disagrees_warns(copy_trip):
    t = copy_trip(JINAN)
    it = load(t, "itinerary.json"); it["summary"]["budget"] = ITEMS; it["summary"]["total"] = "约 ¥3,000"; save(t, "itinerary.json", it)
    assert any("[R-D17]" in w and "1,995" in w for w in validate.check(Trip(t))[1])


def test_amount_must_be_a_number(copy_trip):
    t = copy_trip(JINAN)
    it = load(t, "itinerary.json"); it["summary"]["budget"] = [{"item": "餐饮", "amount": "30+54"}]; save(t, "itinerary.json", it)
    assert any("[R-D17]" in w and "餐饮" in w for w in validate.check(Trip(t))[1])


# interrogate findings (2026-12-02)
def test_malformed_budget_does_not_crash_validate(copy_trip):
    t = copy_trip(XIAMEN)
    for bad in (5, "x", None, [1, None]):
        it = load(t, "itinerary.json"); it["summary"]["budget"] = bad; save(t, "itinerary.json", it)
        validate.check(Trip(t))
    from tripkit.budget import issues
    issues([1])


def test_total_text_with_another_number_first_is_compared_by_its_amount(copy_trip):
    t = copy_trip(XIAMEN)
    it = load(t, "itinerary.json"); it["summary"]["total"] = "2 人共约 ¥4,400"; save(t, "itinerary.json", it)
    assert not [w for w in validate.check(Trip(t))[1] if "[R-D17]" in w]


def test_boolean_amount_is_not_money(copy_trip):
    assert display_rows([{"item": "x", "amount": True}])[0][2] != "¥1"
    t = copy_trip(JINAN)
    it = load(t, "itinerary.json"); it["summary"]["budget"] = [{"item": "x", "amount": True}]; save(t, "itinerary.json", it)
    assert any("[R-D17]" in w for w in validate.check(Trip(t))[1])

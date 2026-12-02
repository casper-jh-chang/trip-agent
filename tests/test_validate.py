"""`trip validate`: the consistency checks every agent must run before reporting (R-C2).

Each case below is a mistake that was made by hand on a real build:
- an excluded place sneaking back into the itinerary or the roadbook (Xiamen: 铁路公园);
- a pin without coordinates or popup text (never guess coordinates, R-D3);
- pins out of visiting order, or schedule rows pointing at a pin that does not exist;
- a landmark card missing fields, or the roadbook not mentioning a pin.
"""
from conftest import JINAN, XIAMEN, load, save
from tripkit import validate
from tripkit.trip import Trip


def run(path):
    return validate.check(Trip(path))


def test_golden_and_jinan_samples_have_no_errors():
    assert run(XIAMEN)[0] == []
    assert run(JINAN)[0] == []


def test_pins_must_be_numbered_in_visiting_order(copy_trip):
    t = copy_trip(JINAN); it = load(t, "itinerary.json")
    it["days"][0]["pins"][1]["n"] = 9
    save(t, "itinerary.json", it)
    assert any("numbered 1..n" in e for e in run(t)[0])


def test_missing_coordinates_is_an_error(copy_trip):
    t = copy_trip(JINAN); it = load(t, "itinerary.json")
    del it["days"][1]["pins"][0]["lat"]
    save(t, "itinerary.json", it)
    assert any("missing lon/lat" in e for e in run(t)[0])


def test_missing_popup_info_is_an_error(copy_trip):
    t = copy_trip(JINAN); it = load(t, "itinerary.json")
    it["days"][0]["pins"][0].pop("info", None)
    save(t, "itinerary.json", it)
    assert any("missing info" in e for e in run(t)[0])


def test_excluded_place_in_itinerary_is_an_error_and_in_roadbook_a_warning(copy_trip):
    t = copy_trip(JINAN)
    p = load(t, "preferences.json"); p["exclude"].append("测试排除地")
    save(t, "preferences.json", p)
    it = load(t, "itinerary.json"); it["days"][0]["pins"][0]["t"] = "测试排除地"
    save(t, "itinerary.json", it)
    open(f"{t}/roadbook.md", "a", encoding="utf-8").write("\n测试排除地\n")
    errs, warns = run(t)
    assert any("matches excluded" in e for e in errs)
    assert any("roadbook.md mentions excluded" in w for w in warns)


def test_schedule_row_pointing_to_missing_pin_is_an_error(copy_trip):
    t = copy_trip(JINAN); it = load(t, "itinerary.json")
    it["days"][2]["sched"].append(["23:00", "多出来的一行", 99])
    save(t, "itinerary.json", it)
    assert any("missing pin 99" in e for e in run(t)[0])


def test_landmark_card_must_be_complete(copy_trip):
    t = copy_trip(JINAN); it = load(t, "itinerary.json")
    it["days"][0]["hl"] = [{"k": "test", "t": "测试地标", "c": "x", "pin": 1, "card": {"time": "1h"}}]
    save(t, "itinerary.json", it)
    errs, warns = run(t)
    assert any("card missing 'en'" in e for e in errs)
    assert any("no site/art/test.webp" in w for w in warns)


def test_roadbook_not_mentioning_a_pin_is_a_warning(copy_trip):
    t = copy_trip(JINAN); it = load(t, "itinerary.json")
    it["days"][0]["pins"][0]["t"] = "路书里没有的地方"
    save(t, "itinerary.json", it)
    errs, warns = run(t)
    assert not errs and any("does not mention '路书里没有的地方'" in w for w in warns)

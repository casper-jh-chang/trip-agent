"""Guards against exclude[] matched as a bare substring (R-P4, R-P6): in Jinan "芙蓉街" meant the snack street,
but as a substring it also excluded every shop on the street, including THANK BAR. The isolated-pin check
backs R-D16: a geocode that lands in another city leaves a pin far from all the others.
"""
from conftest import JINAN, load, save
from tripkit import validate
from tripkit.trip import Trip

HEFEI = (117.283, 31.861)


def setup(t, exclude, kinds=None, title=None, kind=None, day=1, n=1):
    p = load(t, "preferences.json"); p["exclude"] = exclude
    if kinds is not None:
        p["exclude_kind"] = kinds
    save(t, "preferences.json", p)
    if title:
        it = load(t, "itinerary.json"); pin = it["days"][day - 1]["pins"][n - 1]; pin["t"] = title
        if kind:
            pin["kind"] = kind
        save(t, "itinerary.json", it)


def check(t):
    return validate.check(Trip(t))


def test_hotel_named_after_an_excluded_place_passes(copy_trip):
    t = copy_trip(JINAN)
    setup(t, ["趵突泉"], title="济南趵突泉亚朵S酒店", kind="hotel")
    errs, warns = check(t)
    assert not any("趵突泉" in e for e in errs)


def test_the_excluded_place_itself_is_an_error(copy_trip):
    t = copy_trip(JINAN)
    setup(t, ["趵突泉"], title="趵突泉（南门）")
    assert any("matches excluded '趵突泉'" in e for e in check(t)[0])


def test_a_name_that_only_contains_an_excluded_place_is_a_warning(copy_trip):
    t = copy_trip(JINAN)
    setup(t, ["芙蓉街小吃"], [{"name": "芙蓉街小吃", "kind": "place"}], title="芙蓉街小吃一条街夜市")
    errs, warns = check(t)
    assert not any("芙蓉街小吃" in e for e in errs)
    assert any("芙蓉街小吃" in w for w in warns)


def test_a_bar_in_an_excluded_district_is_flagged_for_the_traveller(copy_trip):
    t = copy_trip(JINAN)
    setup(t, ["芙蓉街"], [{"name": "芙蓉街", "kind": "district"}], title="芙蓉街 THANK BAR", kind="bar")
    errs, warns = check(t)
    assert any("district" in w and "芙蓉街" in w for w in warns)


def test_roadbook_mentioning_an_excluded_place_is_a_warning(copy_trip):
    t = copy_trip(JINAN)
    setup(t, ["趵突泉"])
    open(f"{t}/roadbook.md", "a", encoding="utf-8").write("\n- 避雷：趵突泉周末人很多，这次不去。\n")
    errs, warns = check(t)
    assert not any("趵突泉" in e for e in errs) and any("roadbook.md mentions excluded '趵突泉'" in w for w in warns)


def test_isolated_pin_warns(copy_trip):
    t = copy_trip(JINAN)
    it = load(t, "itinerary.json"); it["days"][3]["pins"][2].update(lon=HEFEI[0], lat=HEFEI[1])
    save(t, "itinerary.json", it)
    assert any("isolated" in w and "day 4 pin 3" in w for w in check(t)[1])


def test_zhangqiu_day_trip_is_not_isolated():
    assert not any("isolated" in w for w in validate.check(Trip(JINAN))[1])


def test_excluded_museum_or_restaurant_pin_is_an_error(copy_trip):
    t = copy_trip(JINAN)
    setup(t, ["山东博物馆", "广源居鲁菜馆"], title="山东博物馆", day=2, n=3)
    errs = check(t)[0]
    assert any("'山东博物馆'" in e for e in errs) and any("'广源居鲁菜馆'" in e for e in errs)


def test_null_exclude_fields_do_not_crash(copy_trip):
    t = copy_trip(JINAN)
    p = load(t, "preferences.json"); p["exclude_kind"] = None; p["exclude"] = None; save(t, "preferences.json", p)
    check(t)

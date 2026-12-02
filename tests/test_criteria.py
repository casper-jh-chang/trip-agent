"""Guards against the Jinan run's root cause: the agent searched by its own standards (rankings,
"not 网红", "near the sights") instead of the traveller's, and nobody saw those standards
before the search.
"""
import json
import os

import jsonschema
import pytest

from conftest import JINAN, ROOT, load, save
from tripkit import criteria, validate
from tripkit.trip import Trip

EXAMPLE = os.path.join(ROOT, "docs", "design", "criteria-example", "jinan-2026.criteria.json")
with open(os.path.join(ROOT, "schemas", "criteria.schema.json"), encoding="utf-8") as f:
    SCHEMA = json.load(f)


def schema_errors(data):
    return [f"{list(e.path)}: {e.message}" for e in jsonschema.Draft202012Validator(SCHEMA).iter_errors(data)]


def fired(path, rule="R-P9"):
    errs, ws = validate.check(Trip(path))
    assert errs == []
    return [w for w in ws if f"[{rule}]" in w]


def test_example_matches_schema():
    assert schema_errors(json.load(open(EXAMPLE, encoding="utf-8"))) == []


def test_draft_from_jinan_preferences(copy_trip):
    t = copy_trip(JINAN)
    c = criteria.draft(Trip(t))
    assert schema_errors(c) == []
    assert os.path.exists(f"{t}/criteria.json")
    assert {"sight", "meal", "snack", "bar", "cafe", "hotel"} <= set(c["categories"])
    assert c["confirmed"] is False
    assert c["global"]["photo_need"]["status"] == "assumed"
    assert any("出片" in q for q in c["open_questions"])
    hype = {k: next(s["points"] for s in v["score"] if s["signal"].startswith("网红")) for k, v in c["categories"].items() if k != "hotel"}
    assert hype == {"sight": 0, "meal": -1, "snack": 0, "bar": 0, "cafe": 0}


def test_draft_asks_only_about_what_the_traveller_wants(copy_trip):
    t = copy_trip(JINAN)
    p = load(t, "preferences.json")
    p["bar"] = {"drinks": False}; p["food"]["coffee"] = False; p["photo_need"] = "high"
    save(t, "preferences.json", p)
    c = criteria.draft(Trip(t))
    assert "bar" not in c["categories"] and "cafe" not in c["categories"]
    assert not any("出片" in q for q in c["open_questions"])
    assert next(s["points"] for s in c["categories"]["meal"]["score"] if s["signal"].startswith("网红")) == 1


def test_draft_does_not_overwrite_edited_criteria(copy_trip):
    t = copy_trip(JINAN)
    c = criteria.draft(Trip(t)); c["categories"]["meal"]["goal"] = "用户改过的目标"; save(t, "criteria.json", c)
    assert criteria.draft(Trip(t))["categories"]["meal"]["goal"] == "用户改过的目标"


def test_every_source_reference_resolves_in_draft(copy_trip):
    c = criteria.draft(Trip(copy_trip(JINAN)))
    assert criteria.unresolved_refs(c) == []


def test_render_marks_proposals_and_lists_open_questions(copy_trip):
    t = copy_trip(JINAN)
    criteria.draft(Trip(t))
    md = criteria.render(Trip(t))
    assert md == open(f"{t}/criteria.md", encoding="utf-8").read()
    assert "我的提议" in md and "先确认" in md
    for heading in ("## 景点", "## 正餐", "## 酒吧", "## 酒店"):
        assert heading in md
    assert "我不会用的标准" in md


def test_render_example():
    md = criteria.render_data(json.load(open(EXAMPLE, encoding="utf-8")))
    assert "老城 2 公里内" in md and "奥体西路亚朵 S" in md


def test_confirm_refuses_while_questions_are_open(copy_trip):
    t = copy_trip(JINAN)
    criteria.draft(Trip(t))
    with pytest.raises(SystemExit):
        criteria.confirm(Trip(t))
    c = load(t, "criteria.json"); c["open_questions"] = []; save(t, "criteria.json", c)
    criteria.confirm(Trip(t))
    assert load(t, "criteria.json")["confirmed"] is True


def test_research_without_criteria_warns(copy_trip):
    assert any("criteria.json" in w for w in fired(copy_trip(JINAN)))


def test_unconfirmed_criteria_warn(copy_trip):
    t = copy_trip(JINAN)
    criteria.draft(Trip(t))
    assert any("not confirmed" in w for w in fired(t))


def put_example(t, **changes):
    c = json.load(open(EXAMPLE, encoding="utf-8"))
    c.update(confirmed=True, open_questions=[], **changes)
    save(t, "criteria.json", c)
    return c


def test_seed_that_never_reached_research_warns(copy_trip):
    t = copy_trip(JINAN); put_example(t)
    msgs = " ".join(fired(t))
    assert "焕新烧烤" in msgs and "陈氏肥蛤" in msgs


def test_drop_reason_using_a_rejected_criterion_warns(copy_trip):
    t = copy_trip(JINAN); put_example(t)
    r = load(t, "research.json")
    r["places"].append({"name": "某酒吧", "type": "酒吧", "category": "bar", "verdict": "drop", "reason": "网红打卡店"})
    save(t, "research.json", r)
    assert any("某酒吧" in w for w in fired(t))


def test_unresolved_source_reference_warns(copy_trip):
    t = copy_trip(JINAN)
    c = put_example(t)
    c["categories"]["meal"]["score"][0]["from"] = ["U99"]
    save(t, "criteria.json", c)
    assert any("U99" in w for w in fired(t))


# interrogate findings (2026-12-02)
from conftest import XIAMEN


def test_draft_and_render_work_on_the_golden_example(copy_trip):
    t = copy_trip(XIAMEN)
    c = criteria.draft(Trip(t))
    assert schema_errors(c) == []
    assert c["categories"]["hotel"]["seed"]["names"] == ["亚朵见野 · 沙坡尾海景店", "厦门航空费尔蒙"]
    criteria.render(Trip(t))
    c["open_questions"] = []; save(t, "criteria.json", c)
    criteria.confirm(Trip(t))
    assert fired(t) == []


def test_draft_survives_null_and_missing_preferences(copy_trip):
    t = copy_trip(JINAN)
    p = load(t, "preferences.json")
    p.update(style=None, destination=None, limits={"walk_km": 5}, food={"coffee": True}); p.pop("visit", None)
    save(t, "preferences.json", p)
    it = load(t, "itinerary.json"); it["city_zh"] = ""; save(t, "itinerary.json", it)
    c = criteria.draft(Trip(t))
    assert schema_errors(c) == []
    md = criteria.render(Trip(t))
    assert "None" not in md
    assert any("第一次" in q for q in c["open_questions"]) and any("目的地" in q for q in c["open_questions"])


def test_answered_photo_need_is_labelled_as_the_travellers(copy_trip):
    t = copy_trip(JINAN)
    p = load(t, "preferences.json"); p["photo_need"] = "high"; save(t, "preferences.json", p)
    criteria.draft(Trip(t))
    assert "出片需求：专程出片。（你说的）" in criteria.render(Trip(t))


def test_must_places_are_coverage_not_seeds(copy_trip):
    c = criteria.draft(Trip(copy_trip(JINAN)))
    assert "seed" not in c["categories"]["sight"]
    assert any("大明湖" in r["rule"] for r in c["categories"]["sight"]["coverage"])


def test_validate_survives_malformed_criteria(copy_trip):
    t = copy_trip(JINAN)
    save(t, "criteria.json", ["not", "an", "object"])
    assert any("not an object" in w for w in fired(t))
    c = put_example(t); c["confirmed"] = "false"; save(t, "criteria.json", c)
    assert any("not confirmed" in w for w in fired(t))


def test_negated_rejected_term_is_not_flagged(copy_trip):
    t = copy_trip(JINAN); put_example(t)
    r = load(t, "research.json")
    r["places"].append({"name": "吧A", "type": "酒吧", "category": "bar", "verdict": "drop", "reason": "不是网红店，但已歇业"})
    save(t, "research.json", r)
    assert not any("吧A" in w for w in fired(t))

"""Every stage hands data to the next through JSON files, so the files must match schemas/.

Guards against: a skill or an agent writing a field in the wrong shape and the next stage
failing far away from the cause (TripStar spends ~200 lines repairing broken LLM JSON;
we validate the contract instead).
"""
import json
import os

import jsonschema
import pytest

from conftest import JINAN, ROOT, XIAMEN

SCHEMAS = os.path.join(ROOT, "schemas")
CASES = [
    (XIAMEN, "preferences.json", "preferences"),
    (XIAMEN, "itinerary.json", "itinerary"),
    (XIAMEN, "hotels.json", "hotels"),
    (XIAMEN, "research.sample.json", "research"),
    (JINAN, "preferences.json", "preferences"),
    (JINAN, "itinerary.json", "itinerary"),
    (JINAN, "hotels.json", "hotels"),
    (JINAN, "research.json", "research"),
]


def schema(name):
    return json.load(open(os.path.join(SCHEMAS, f"{name}.schema.json"), encoding="utf-8"))


@pytest.mark.parametrize("name", ["preferences", "itinerary", "hotels", "research"])
def test_schema_files_are_valid_json_schema(name):
    jsonschema.Draft202012Validator.check_schema(schema(name))


@pytest.mark.parametrize("root,fname,sname", CASES, ids=[f"{os.path.basename(os.path.dirname(r))}-{f}" for r, f, _ in CASES])
def test_sample_trips_match_schema(root, fname, sname):
    data = json.load(open(os.path.join(root, fname), encoding="utf-8"))
    errors = [f"{list(e.path)}: {e.message}" for e in jsonschema.Draft202012Validator(schema(sname)).iter_errors(data)]
    assert not errors, errors[:5]


def test_research_verdict_must_be_keep_or_drop():
    data = json.load(open(os.path.join(JINAN, "research.json"), encoding="utf-8"))
    data["places"][0]["verdict"] = "maybe"
    assert list(jsonschema.Draft202012Validator(schema("research")).iter_errors(data))

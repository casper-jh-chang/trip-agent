"""Guards against: the scorer crashing on a real, partly built trip (the Jinan DeepSeek run), or writing into the golden folder."""
import os

from conftest import JINAN, XIAMEN
from tripkit.compare import compare
from tripkit.trip import Trip


def scores(rows):
    by = {}
    for stage, _, ok, _ in rows:
        a, b = by.get(stage, (0, 0)); by[stage] = (a + bool(ok), b + 1)
    return by


def test_compare_jinan_run_against_golden(copy_trip):
    t = copy_trip(JINAN)
    rows = compare(Trip(t), Trip(XIAMEN))
    by = scores(rows)
    assert {"intake", "research", "hotel", "planner", "map", "web", "qa"} <= set(by)
    assert by["intake"] == (3, 4), "the Jinan run predates search criteria (R-P9)"
    assert by["hotel"][0] >= 3
    assert os.path.exists(f"{t}/qa/compare.md")


def test_compare_does_not_write_into_the_golden_folder(copy_trip):
    before = set(os.listdir(XIAMEN))
    compare(Trip(copy_trip(JINAN)), Trip(XIAMEN))
    assert set(os.listdir(XIAMEN)) == before

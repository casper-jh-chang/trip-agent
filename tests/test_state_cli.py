"""Workflow state and the `trip` entry point.

Guards against: a new session or another agent being unable to resume (state.json), an
invalid stage name slipping in, and `bin/trip validate` not failing the shell when there are
errors (agents rely on the exit code).
"""
import os
import subprocess
import sys

import pytest

from conftest import JINAN, ROOT, load, save
from tripkit.misc import state_get, state_set
from tripkit.trip import Trip

TRIP = os.path.join(ROOT, "bin", "trip")
ENV = {**os.environ, "TRIP_PYTHON": sys.executable}


def test_state_round_trip(copy_trip):
    t = Trip(copy_trip(JINAN))
    state_set(t, stage="web", version=3, pending="a|b", note="test")
    s = state_get(t)
    assert (s["stage"], s["version"], s["pending"]) == ("web", 3, ["a", "b"])
    assert s["log"][-1]["note"] == "test"


def test_state_rejects_unknown_stage(copy_trip):
    with pytest.raises(AssertionError):
        state_set(Trip(copy_trip(JINAN)), stage="party")


def test_cli_help():
    r = subprocess.run([TRIP, "--help"], capture_output=True, text=True, env=ENV)
    assert r.returncode == 0 and "trip validate" in r.stdout


def test_cli_validate_exit_code(copy_trip):
    t = copy_trip(JINAN)
    assert subprocess.run([TRIP, "validate", t], capture_output=True, env=ENV).returncode == 0
    it = load(t, "itinerary.json"); del it["days"][0]["pins"][0]["lon"]
    save(t, "itinerary.json", it)
    assert subprocess.run([TRIP, "validate", t], capture_output=True, env=ENV).returncode == 1

"""Guards against: a new session or another agent being unable to resume (state.json), an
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

TRIP = os.path.join(ROOT, "bin", "trip.cmd" if os.name == "nt" else "trip")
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


def test_serve_gives_an_http_url_for_the_site_and_stops(tmp_path):
    import urllib.request
    from tripkit.misc import serve
    (tmp_path / "index.html").write_text("hello", encoding="utf-8")
    with serve(str(tmp_path)) as url:
        assert url.startswith("http://127.0.0.1:")
        assert urllib.request.urlopen(url + "index.html", timeout=5).read() == b"hello"
    with pytest.raises(Exception):
        urllib.request.urlopen(url + "index.html", timeout=2)


def test_doctor_reports_every_area_and_fails_only_on_missing_build_deps(monkeypatch, capsys):
    from tripkit import doctor
    rs = doctor.rows(online=False)
    items = {i for _, i, _ in rs}
    assert {"python", "python packages", "browser QA (trip qa)", "research browser", "network"} <= items
    assert all(s in ("PASS", "WARN", "FAIL") for s, _, _ in rs)
    monkeypatch.setattr(doctor, "PY_DEPS", doctor.PY_DEPS + ["no_such_module_xyz"])
    assert doctor.run() == 1 and "no_such_module_xyz" in capsys.readouterr().out

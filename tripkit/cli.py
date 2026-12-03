"""`trip` command: one entry point for every deterministic step.

  trip doctor [--online]                  check python, packages, playwright, browsers, network
  trip init <trip_dir> [--from examples/xiamen-2026/trip]
  trip state <trip_dir> [--stage S --version N --pending "a|b" --note "..."]
  trip criteria draft|render|confirm <trip_dir>   search criteria from preferences (R-P9)
  trip geocode <trip_dir>                 fill missing pin coordinates (Nominatim)
  trip weather <trip_dir>                 forecast within 7 days, historical average beyond (Open-Meteo, R-T7)
  trip map fetch <trip_dir> [--cache DIR] [--coast FILE]
  trip map render <trip_dir> [--days 1,5]
  trip map routes <trip_dir> [--days 1,5]
  trip map all <trip_dir>                 fetch (if needed) + render + routes
  trip art prompts|post|qc|gallery <trip_dir>
  trip art ingest <trip_dir> <inbox_dir>
  trip web <trip_dir>                     build site/index.html
  trip bundle <trip_dir>                  single offline html in dist/
  trip validate <trip_dir>                consistency checks
  trip build <trip_dir> [--days 2,3]      map all + art post + web + bundle + validate (--days: only those days' maps)
  trip qa <trip_dir|url> [--out FILE]     browser acceptance tests (needs node + playwright)
  trip pack <trip_dir>                    zip site/ for deploy
  trip compare <trip_dir> [--golden DIR]  score each stage against the Xiamen example
"""
import argparse
import os
import shutil
import subprocess
import sys

from .trip import Trip

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def days_arg(s):
    return [int(x) for x in s.split(",") if x] if s else None


def setup_env():
    """Same behaviour on every OS and however `trip` is started (bin/trip, bin/trip.cmd, the pip `trip`
    command, python -m tripkit). Windows consoles and pipes default to a legacy code page (GBK, cp1252),
    so printing Chinese crashed; matplotlib rebuilt its font cache on every render without a cache dir."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure") and (stream.encoding or "").lower().replace("-", "") != "utf8":
            stream.reconfigure(encoding="utf-8", errors="replace")
    if not os.environ.get("MPLCONFIGDIR"):
        mpl = os.path.join(ROOT, ".cache", "mpl")
        try:
            os.makedirs(mpl, exist_ok=True)
            os.environ["MPLCONFIGDIR"] = mpl
        except OSError:
            pass  # read-only install: matplotlib falls back to its own default


def main(argv=None):
    setup_env()
    ap = argparse.ArgumentParser(prog="trip", description=__doc__, epilog=f"python: {sys.executable}",
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("doctor"); p.add_argument("--online", action="store_true")
    p = sub.add_parser("init"); p.add_argument("dir"); p.add_argument("--from", dest="src")
    p = sub.add_parser("state"); p.add_argument("dir"); p.add_argument("--stage"); p.add_argument("--version"); p.add_argument("--pending"); p.add_argument("--note")
    p = sub.add_parser("criteria"); p.add_argument("action", choices=["draft", "render", "confirm"]); p.add_argument("dir")
    p = sub.add_parser("geocode"); p.add_argument("dir")
    p = sub.add_parser("weather"); p.add_argument("dir")
    p = sub.add_parser("map"); p.add_argument("action", choices=["fetch", "render", "routes", "all"]); p.add_argument("dir")
    p.add_argument("--days"); p.add_argument("--cache"); p.add_argument("--coast")
    p = sub.add_parser("art"); p.add_argument("action", choices=["prompts", "ingest", "post", "qc", "gallery"]); p.add_argument("dir"); p.add_argument("inbox", nargs="?")
    for c in ("web", "bundle", "validate", "pack"):
        p = sub.add_parser(c); p.add_argument("dir")
    p = sub.add_parser("build"); p.add_argument("dir"); p.add_argument("--days", help="only re-render and re-route these days, e.g. 2,3")
    p = sub.add_parser("compare"); p.add_argument("dir"); p.add_argument("--golden", default=os.path.join(ROOT, "examples", "xiamen-2026", "trip"))
    p = sub.add_parser("qa"); p.add_argument("target"); p.add_argument("--out"); p.add_argument("--sizes", default="1440x900,1280x800,762x842,375x812")
    p.add_argument("--only", help="one size, e.g. 375x812 (shortcut for --sizes)")
    a = ap.parse_args(argv)

    if a.cmd == "doctor":
        from . import doctor; sys.exit(doctor.run(a.online))
    if a.cmd == "qa":
        script = os.path.join(ROOT, "tripkit", "qa", "run_qa.mjs")
        out = a.out or (os.path.join(a.target, "qa", "report.md") if os.path.isdir(a.target) else "qa-report.md")
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        if not shutil.which("node"):
            sys.exit("node is required for `trip qa` (or paste tripkit/qa/checks.js into your agent's browser, see skills/trip-qa/SKILL.md)")
        sizes = a.only or a.sizes
        if not os.path.isdir(a.target):
            sys.exit(subprocess.call(["node", script, a.target, out, sizes]))
        from .misc import serve
        with serve(os.path.join(a.target, "site")) as url:  # R-C5: vector layers only load over http
            sys.exit(subprocess.call(["node", script, url, out, sizes]))

    if a.cmd in ("init", "compare"):
        need = a.src if a.cmd == "init" and a.src else (a.golden if a.cmd == "compare" else os.path.join(ROOT, "skills", "trip-planner", "assets", "blank_trip"))
        if not os.path.isdir(need):
            sys.exit(f"{need} not found: `trip {a.cmd}` needs a repo checkout (git clone, then pip install -e .)")
    t = Trip(a.dir)
    if a.cmd == "init":
        os.makedirs(a.dir, exist_ok=True)
        src = a.src or os.path.join(ROOT, "skills", "trip-planner", "assets", "blank_trip")
        for f in os.listdir(src):
            s = os.path.join(src, f)
            if os.path.isfile(s) and not os.path.exists(os.path.join(a.dir, f)):
                shutil.copy(s, a.dir)
        print("init", a.dir, os.listdir(a.dir))
    elif a.cmd == "state":
        from .misc import state_get, state_set
        state_set(t, a.stage, a.version, a.pending, a.note) if (a.stage or a.version or a.pending is not None or a.note) else state_get(t)
    elif a.cmd == "criteria":
        from . import criteria
        if a.action == "draft":
            criteria.draft(t); criteria.render(t)
        else:
            getattr(criteria, a.action)(t)
    elif a.cmd == "weather":
        from . import weather; print(weather.markdown(weather.build(t)))
    elif a.cmd == "geocode":
        from .misc import geocode_missing; geocode_missing(t)
    elif a.cmd == "map":
        from . import osm, render, routes
        if a.action == "fetch" or (a.action == "all" and not osm.cache_covers_pins(t)):
            osm.fetch(t, a.cache, a.coast)
        if a.action in ("render", "all"):
            render.render_all(t, days_arg(a.days))
        if a.action in ("routes", "all"):
            routes.build(t, days_arg(a.days))
    elif a.cmd == "art":
        from . import art
        if a.action == "ingest":
            if not a.inbox: sys.exit("usage: trip art ingest <trip_dir> <inbox_dir>")
            art.ingest(t, a.inbox)
        else:
            getattr(art, a.action)(t)
    elif a.cmd == "web":
        from . import web; web.build(t)
    elif a.cmd == "bundle":
        from . import bundle; bundle.build(t)
    elif a.cmd == "validate":
        from . import validate; errs, _ = validate.check(t); sys.exit(1 if errs else 0)
    elif a.cmd == "compare":
        from .compare import compare; compare(t, Trip(a.golden))
    elif a.cmd == "pack":
        from .misc import pack; pack(t)
    elif a.cmd == "build":
        from . import osm, render, routes, art, web, bundle, validate
        if not osm.cache_covers_pins(t): osm.fetch(t)
        days = days_arg(a.days)
        render.render_all(t, days); routes.build(t, days)
        if os.path.isdir(t.p("art", "inbox")): art.post(t)
        web.build(t); bundle.build(t); validate.check(t)


if __name__ == "__main__":
    main()

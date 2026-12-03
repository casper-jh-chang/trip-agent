"""`trip doctor`: check the environment once, before a build, instead of failing one step at a time.

Every row is PASS / WARN / FAIL with the fix. FAIL means a build step cannot run; WARN means an optional
part (browser QA, a research browser, network) is missing. Missing pieces are reported, never faked (R-D3).
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY_DEPS = ["osmnx", "geopandas", "shapely", "pyproj", "matplotlib", "networkx", "numpy", "PIL", "requests"]


def _node_playwright():
    """(ok, detail) for the playwright package and the browser trip qa will drive (tripkit/qa/browser.mjs)."""
    if not shutil.which("node"):
        return False, "node not found: run bin/setup (needed only for `trip qa`)"
    js = ("const {chromium}=require('playwright');import('./browser.mjs').then(m=>"
          "console.log(JSON.stringify(m.findBrowser(chromium))))")
    r = subprocess.run(["node", "-e", js], cwd=os.path.join(ROOT, "tripkit", "qa"), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    if r.returncode:
        return False, "playwright not installed: run bin/setup (or `npm i` in tripkit/qa)"
    info = json.loads(r.stdout.strip().splitlines()[-1])
    if not info:
        return False, "no browser for trip qa: install Chrome or Edge, or run `npx playwright install chromium` in tripkit/qa"
    return True, f"{info['source']} browser: {info['path']}"


def venv_python(root=ROOT):
    """The repo .venv interpreter, if any: .venv/bin/python on macOS / Linux, .venv\\Scripts\\python.exe on Windows."""
    for p in (os.path.join(root, ".venv", "bin", "python"), os.path.join(root, ".venv", "Scripts", "python.exe")):
        if os.path.exists(p):
            return p
    return None


def rows(online=False):
    out = []
    add = lambda status, item, detail: out.append((status, item, detail))

    v = sys.version_info
    add("PASS" if v >= (3, 10) else "FAIL", "python", f"{sys.executable} {v.major}.{v.minor}.{v.micro}" + ("" if v >= (3, 10) else " (need 3.10+)"))
    venv = venv_python()
    if os.environ.get("TRIP_PYTHON"):
        add("PASS", "interpreter choice", f"TRIP_PYTHON={os.environ['TRIP_PYTHON']}")
    elif venv:
        add("PASS", "interpreter choice", f"bin/trip uses the repo .venv ({venv})")
    elif os.name == "nt":
        add("WARN", "interpreter choice", "no .venv in the repo: bin\\trip.cmd uses py -3 / python; create one with `py -3 -m venv .venv` then `.venv\\Scripts\\pip install -e .`")
    else:
        add("WARN", "interpreter choice", "no .venv in the repo: bin/trip uses python3; create one with `python3 -m venv .venv && .venv/bin/pip install -e .`")

    missing = [m for m in PY_DEPS if importlib.util.find_spec(m) is None]
    add("FAIL" if missing else "PASS", "python packages", f"missing {missing}: run `pip install -e .` with this interpreter" if missing else ", ".join(PY_DEPS))

    mpl = os.environ.get("MPLCONFIGDIR", "")
    add("PASS" if mpl and os.access(mpl, os.W_OK) else "WARN", "matplotlib cache",
        mpl or "MPLCONFIGDIR not set and .cache/mpl not writable: every render rebuilds the font cache")

    ok, detail = _node_playwright()
    add("PASS" if ok else "WARN", "browser QA (trip qa)", detail)

    research = [n for n in ("ego-browser",) if shutil.which(n)]
    add("PASS" if research else "WARN", "research browser",
        f"found {research[0]}" if research else "no Ego Lite on PATH: research needs a logged-in browser (Ego Lite, computer use, or your agent's browser; see skills/trip-browser/SKILL.md)")

    if online:
        for name, url in (("OpenStreetMap Overpass", "https://overpass-api.de/api/status"), ("Nominatim", "https://nominatim.openstreetmap.org/status")):
            try:
                urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "trip-agent doctor"}), timeout=10)
                add("PASS", name, url)
            except Exception as e:
                add("WARN", name, f"unreachable ({type(e).__name__}): map fetch / geocode will fail; check network or proxy")
    else:
        add("WARN", "network", "not checked: run `trip doctor --online` to test OpenStreetMap and Nominatim")
    return out


def run(online=False):
    rs = rows(online)
    width = max(len(i) for _, i, _ in rs)
    for status, item, detail in rs:
        print(f"{status:<4}  {item:<{width}}  {detail}")
    fails = sum(s == "FAIL" for s, _, _ in rs)
    print(f"doctor: {fails} fail, {sum(s == 'WARN' for s, _, _ in rs)} warn")
    return 1 if fails else 0

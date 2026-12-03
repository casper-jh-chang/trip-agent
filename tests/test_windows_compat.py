"""Guards against: trip-agent breaking on Windows (2026-12-03, before the first Windows test run).
Chinese Windows defaults files and pipes to GBK (cp936) and English Windows to cp1252, so any text
read or write without an explicit encoding, and any print of Chinese, could crash or garble;
bin/trip is bash-only; the repo .venv lives in .venv\\Scripts there; and a CRLF bin/trip breaks Git Bash.
The legacy-encoding run below reproduces the Windows behaviour on macOS / Linux CI.
"""
import ast
import glob
import os
import subprocess
import sys

import pytest

from conftest import JINAN, ROOT

TRIP = os.path.join(ROOT, "bin", "trip.cmd" if os.name == "nt" else "trip")
SOURCES = sorted(glob.glob(os.path.join(ROOT, "tripkit", "*.py")))


def _calls(path, name):
    tree = ast.parse(open(path, encoding="utf-8").read(), path)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func
            fname = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else None)
            if fname == name:
                yield node


def _kw(node, key):
    return any(k.arg == key for k in node.keywords)


def _mode(node):
    if len(node.args) > 1 and isinstance(node.args[1], ast.Constant):
        return node.args[1].value
    for k in node.keywords:
        if k.arg == "mode" and isinstance(k.value, ast.Constant):
            return k.value.value
    return "r"


def test_every_text_open_names_utf8():
    bad = []
    for path in SOURCES:
        for node in _calls(path, "open"):
            if isinstance(node.func, ast.Attribute):
                continue  # Image.open, zipfile.open, ...
            if "b" not in _mode(node) and not _kw(node, "encoding"):
                bad.append(f"{os.path.relpath(path, ROOT)}:{node.lineno}")
        for meth in ("read_text", "write_text"):
            for node in _calls(path, meth):
                if not _kw(node, "encoding"):
                    bad.append(f"{os.path.relpath(path, ROOT)}:{node.lineno} {meth}")
    assert not bad, "text I/O without encoding='utf-8' (breaks on Windows): " + ", ".join(bad)


def test_text_subprocess_output_names_utf8():
    bad = [f"{os.path.relpath(p, ROOT)}:{n.lineno}" for p in SOURCES for n in _calls(p, "run")
           if _kw(n, "text") and not _kw(n, "encoding")]
    assert not bad, bad


@pytest.mark.skipif(os.name == "nt", reason="simulates a non-UTF-8 locale on macOS / Linux")
@pytest.mark.parametrize("cmd", [["state"], ["validate"], ["compare"], ["web"], ["criteria", "draft"]])
def test_commands_run_under_a_legacy_encoding(copy_trip, cmd):
    t = copy_trip(JINAN)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("LC_", "PYTHONIO", "MPLCONFIGDIR"))}
    env.update(LANG="C", LC_ALL="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0", TRIP_PYTHON=sys.executable)
    r = subprocess.run([TRIP, *cmd, t], capture_output=True, env=env)
    out = r.stdout.decode("utf-8")  # output is UTF-8 whatever the locale
    assert r.returncode == 0, r.stderr.decode("utf-8", "replace")
    if cmd[0] in ("state", "compare"):
        assert any(ord(c) > 127 for c in out), "expected Chinese in the output"


def test_entry_point_sets_a_matplotlib_cache_dir():
    env = {k: v for k, v in os.environ.items() if k != "MPLCONFIGDIR"}
    code = "import os; from tripkit.cli import setup_env; setup_env(); print(os.environ['MPLCONFIGDIR'])"
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, encoding="utf-8", env=env, cwd=ROOT)
    assert r.returncode == 0, r.stderr
    assert os.path.normpath(r.stdout.strip()) == os.path.join(ROOT, ".cache", "mpl")


def test_python_dash_m_tripkit_works():
    r = subprocess.run([sys.executable, "-m", "tripkit", "--help"], capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    assert r.returncode == 0 and "trip validate" in r.stdout


@pytest.mark.parametrize("layout", [("bin", "python"), ("Scripts", "python.exe")])
def test_doctor_finds_the_venv_on_every_os(tmp_path, layout):
    from tripkit.doctor import venv_python
    assert venv_python(str(tmp_path)) is None
    p = tmp_path / ".venv" / layout[0] / layout[1]
    p.parent.mkdir(parents=True); p.write_bytes(b"")
    assert venv_python(str(tmp_path)) == str(p)


def test_line_endings_are_pinned():
    rules = open(os.path.join(ROOT, ".gitattributes"), encoding="utf-8").read()
    assert "bin/trip text eol=lf" in rules and "*.cmd text eol=crlf" in rules
    assert b"\r" not in open(os.path.join(ROOT, "bin", "trip"), "rb").read()
    assert os.path.exists(os.path.join(ROOT, "bin", "trip.cmd"))

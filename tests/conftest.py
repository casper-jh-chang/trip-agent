"""Shared fixtures for the offline test suite.

Two real trips are used as regression samples:
- examples/xiamen-2026/trip  the golden example (the trip this project was built from)
- tests/fixtures/jinan-2026  the DeepSeek-harness run of 2026-12-01 (Jinan, 4 days); kept as-is

Tests never touch the network and never write into these folders: anything that writes
works on a copy under pytest's tmp_path.
"""
import json
import os
import shutil
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

XIAMEN = os.path.join(ROOT, "examples", "xiamen-2026", "trip")
JINAN = os.path.join(ROOT, "tests", "fixtures", "jinan-2026")


@pytest.fixture
def copy_trip(tmp_path):
    """copy_trip(src) -> path of a writable copy of a trip folder."""
    def _copy(src, name=None):
        dst = tmp_path / (name or os.path.basename(src.rstrip("/")) or "trip")
        shutil.copytree(src, dst)
        return str(dst)
    return _copy


def load(path, name):
    with open(os.path.join(path, name), encoding="utf-8") as f:
        return json.load(f)


def save(path, name, data):
    with open(os.path.join(path, name), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

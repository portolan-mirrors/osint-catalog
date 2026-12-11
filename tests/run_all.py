#!/usr/bin/env python3
"""Run every gate. Exit non-zero if any fails.

The list is explicit rather than globbed so that the gates are visible in one
place and adding one is a deliberate edit. Run from anywhere:

    python3 tests/run_all.py
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

TESTS = [
    "test_links.py",
    "test_publish.py",
    "test_upload_data.py",
    "test_stac_valid.py",
    "test_boundary.py",  # registry mode/license_class, asset checksums, publish boundary, reachability
    "test_conformance.py",
    "test_styles.py",      # legend classes vs data; values skip without staged data
    "test_queries.py",     # documented SQL; skips under CI_LIGHT unless OSINT_QUERY_REMOTE=1
    "test_raster_samples.py",  # documented Python/rasterio recipes for the COG collections
]

# A plain script, run with the interpreter directly: each one is dependency-free
# and prints its own skip/error lines (see each file's own docstring).
PLAIN = [n for n in TESTS if (HERE / n).exists()]

failed = []
for name in PLAIN:
    path = HERE / name
    print(f"\n=== {name} " + "=" * (60 - len(name)), flush=True)
    if subprocess.run([sys.executable, str(path)], cwd=ROOT).returncode != 0:
        failed.append(name)

# test_tiles.py (the tylertoo tile-budget and z0 point-count gate) is a
# pytest module, not a standalone script: it needs pytest's skip and
# parametrize machinery. cwd=ROOT so the repo-root conftest.py puts tools/ on
# sys.path the same way a plain `pytest` call does.
tiles = HERE / "test_tiles.py"
if tiles.exists():
    print("\n=== test_tiles.py " + "=" * 42, flush=True)
    if subprocess.run(
        [sys.executable, "-m", "pytest", str(tiles), "-q"], cwd=ROOT
    ).returncode != 0:
        failed.append("test_tiles.py")

# tests/gur/ is the GUR scraper's own pytest package. It is not a gate in the
# TESTS list above (nothing here edits it), but run_all.py is the one command
# that gates the whole repository, so it runs it too.
gur_dir = HERE / "gur"
if gur_dir.exists():
    print("\n=== tests/gur/ " + "=" * 46, flush=True)
    if subprocess.run(
        [sys.executable, "-m", "pytest", str(gur_dir), "-q"], cwd=ROOT
    ).returncode != 0:
        failed.append("tests/gur/")

print()
if failed:
    print("FAILED: " + ", ".join(failed))
    raise SystemExit(1)
print("all gates passed")

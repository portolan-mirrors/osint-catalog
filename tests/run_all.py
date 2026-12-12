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
    "test_readme_counts_match.py",  # a README count disagrees with table:row_count
    "test_spatial_axis_order.py",  # a distance recipe omits geometry_always_xy
]

# These report, and they do not fail the run yet.
#
# The automated-catalog-updates skill says a README must quote no number that
# it measures from the data, because a later extract changes the number and
# nothing rewrites the prose. docs/BUILDER_BRIEF.md says the opposite. It tells
# each builder to "Report the total, with-geometry and tiled counts in README
# and AGENTS.md".
#
# A builder generates its own README, so most counts refresh when the builder
# runs again. The risk is real even so. The firms-conflict-fires README put new
# totals into an old sentence after the slice changed on 2026-12-11, and it
# then read "Sudan is the largest zone, 117,135 of 117,135 rows (78%)".
#
# 478 hits across 39 READMEs today. Making these gates now stops every publish,
# so they report instead. Move them into TESTS once the prose is fixed.
ADVISORY = [
    "test_no_data_numbers.py",  # a README quotes a count that a later extract changes
    "test_no_stale_dates.py",   # a README names an extraction date that is not the first version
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

advisory_hits = []
for name in (n for n in ADVISORY if (HERE / n).exists()):
    print(f"\n=== {name} (advisory) " + "=" * (49 - len(name)), flush=True)
    if subprocess.run([sys.executable, str(HERE / name)], cwd=ROOT).returncode != 0:
        advisory_hits.append(name)

print()
if advisory_hits:
    print("ADVISORY (does not fail the run): " + ", ".join(advisory_hits))
if failed:
    print("FAILED: " + ", ".join(failed))
    raise SystemExit(1)
print("all gates passed")

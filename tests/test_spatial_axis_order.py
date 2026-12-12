#!/usr/bin/env python3
"""Every documented SQL recipe that measures distance must set the axis order.

DuckDB's ST_Distance_Sphere and ST_Distance_Spheroid read the coordinate
axis order from the geometry_always_xy setting. This catalog stores
longitude first, the GeoParquet order. The functions assume latitude first
until a query sets geometry_always_xy.

A recipe that omits the setting is wrong in 2 different ways, by version:

- DuckDB 1.5 and earlier return a wrong number and report no error. Two
  points 1 degree of longitude apart at 60 degrees north measure 111.19 km
  instead of 55.60 km.
- DuckDB 2.0 and later refuse the query.

This gate is static. It reads the documents and needs no data, no network
and no duckdb. tests/test_queries.py runs the same recipes, but it skips
under CI_LIGHT and it passed on DuckDB 1.5 with wrong numbers, so it cannot
catch this.

Run: python3 tests/test_spatial_axis_order.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from publish import load_config  # noqa: E402

config = load_config()
BASE = ROOT / config["publish_dir"]

FENCE = re.compile(r"```sql\n(.*?)```", re.S)
AXIS_SENSITIVE = re.compile(r"ST_Distance_(?:Sphere|Spheroid)", re.I)
SETTING = re.compile(r"SET\s+geometry_always_xy\s*=\s*true", re.I)

if not BASE.exists():
    print(f"skip: {config['publish_dir']}/ does not exist yet; nothing built")
    raise SystemExit(0)

errors: list[str] = []
checked = 0
for doc in sorted(BASE.rglob("*.md")):
    for match in FENCE.finditer(doc.read_text()):
        sql = match.group(1)
        found = AXIS_SENSITIVE.search(sql)
        if not found:
            continue
        checked += 1
        if SETTING.search(sql):
            continue
        errors.append(
            f"{doc.relative_to(ROOT)}: {found.group(0)} runs without "
            f"SET geometry_always_xy = true:\n{sql.strip()[:200]}"
        )

for error in errors:
    print(f"error  {error}")

if errors:
    print(f"\nerror  {len(errors)} recipe(s) measure distance without the axis setting")
    print("Add this line to the recipe's prologue, in the builder:")
    print("  SET geometry_always_xy = true;")
    raise SystemExit(1)

print(f"OK: {checked} distance recipe(s) set the coordinate axis order")

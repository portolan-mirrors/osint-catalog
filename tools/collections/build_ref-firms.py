#!/usr/bin/env python3
"""reference/ref-firms: NASA FIRMS active fire detections, all-time A5 aggregate.

No data here (AGENTS.md "Three collection modes", mode `reference`). This
collection points at NASA FIRMS' active fire archive, already published as
a Portolan catalog
(https://data.source.coop/portolan-mirrors/firms-catalog/catalog.json), and
gives a tested DuckDB recipe that counts all-time fire detections near this
catalog's own `damage-assessments/unosat-gaza-damage` points, using the
upstream's pre-aggregated A5-grid file rather than the raw per-detection
table.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import duckdb  # noqa: E402

import osintcommon as mc  # noqa: E402
import ref_common as rc  # noqa: E402

CID = "ref-firms"
UPSTREAM_COLLECTION = "https://data.source.coop/portolan-mirrors/firms-catalog/detections/collection.json"
UPSTREAM_DATA = "https://data.source.coop/portolan-mirrors/firms-catalog/detections/alltime-r8.parquet"
SENSOR_DATE = "2023-11-26"


def run_recipe() -> dict:
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;")
    gaza = mc.publish_dir("unosat-gaza-damage") / "unosat-gaza-damage.parquet"
    t0 = time.monotonic()
    rows = con.execute(f"""
        WITH damage AS (
            SELECT event, sensor_date, ST_Centroid(geometry) AS pt
            FROM read_parquet('{gaza}')
            WHERE sensor_date = DATE '{SENSOR_DATE}'
        ), fires AS (
            SELECT count, sum_frp, max_frp, geometry AS cell, bbox
            FROM read_parquet('{UPSTREAM_DATA}')
            WHERE bbox.xmin <= 34.56 AND bbox.xmax >= 34.22
              AND bbox.ymin <= 31.59 AND bbox.ymax >= 31.23
        )
        SELECT f.bbox, f.count AS alltime_detections, round(f.sum_frp, 1) AS sum_frp,
               count(DISTINCT d.event) AS damage_points_in_cell
        FROM fires f
        LEFT JOIN damage d
          ON ST_X(d.pt) BETWEEN f.bbox.xmin AND f.bbox.xmax
         AND ST_Y(d.pt) BETWEEN f.bbox.ymin AND f.bbox.ymax
         AND ST_Within(d.pt, f.cell)
        GROUP BY 1, 2, 3
        ORDER BY damage_points_in_cell DESC LIMIT 10
    """).fetchall()
    elapsed = time.monotonic() - t0
    n_cells = con.execute(f"SELECT count(*) FROM read_parquet('{UPSTREAM_DATA}')").fetchone()[0]
    con.close()
    return {"rows": rows, "elapsed": elapsed, "n_cells": n_cells}


def main() -> int:
    p = run_recipe()
    mc.log(CID, f"recipe ran in {p['elapsed']:.1f}s over {p['n_cells']:,} A5 cells worldwide")

    top_md = "\n".join(
        f"| ({bbox['xmin']:.2f}, {bbox['ymin']:.2f}) | {dets:,} | {frp:,.1f} | {pts} |"
        for bbox, dets, frp, pts in p["rows"])

    mc.write_collection(
        collection_id=CID,
        title="Reference: NASA FIRMS all-time fire detection count (A5 grid)",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"No data is mirrored here. This collection points at NASA "
            f"FIRMS' active fire detections, already published as a "
            f"Portolan catalog at [{UPSTREAM_COLLECTION}]({UPSTREAM_COLLECTION}), "
            f"and documents a tested DuckDB recipe that counts all-time "
            f"fire detections in the NASA A5 grid cells (resolution 8, of "
            f"{p['n_cells']:,} cells worldwide) overlapping this catalog's "
            f"own `damage-assessments/unosat-gaza-damage` points from "
            f"{SENSOR_DATE}. The recipe ran in {p['elapsed']:.1f} seconds "
            f"against the live upstream aggregate file; the raw "
            f"per-detection table took 75-141 seconds for the same area in "
            f"testing, so this recipe reads the aggregate instead."
        ),
        keywords=["reference", "FIRMS", "active fire", "A5 grid", "Gaza",
                  mc.license_keyword(CID)],
        # The upstream extent, and not the Gaza window the recipe uses.
        # The asset is the global aggregate, so a reader who follows this
        # pointer reaches every fire on Earth. A Gaza bbox told the browser
        # that the pointer covers 1 degree of it.
        bbox=[-179.9999, -89.6907, 179.9988, 87.4687],
        temporal=(mc.now_iso(), None),
        row_count=None,
        columns=[],
        data_path=None,
        data_title=None,
        pmtiles_path=None,
        pmtiles_title=None,
        styles=[],
        primary_geometry=None,
        extra_links=[
            rc.related_link(UPSTREAM_COLLECTION,
                            "NASA FIRMS active fire detections (upstream Portolan collection)"),
        ],
    )

    body = f"""## What this points at

The [NASA FIRMS mirror](https://data.source.coop/portolan-mirrors/firms-catalog/catalog.json)
is a cloud-native copy of NASA's active fire detections (VIIRS and MODIS).
This collection carries no data of its own: it names
[`detections`]({UPSTREAM_COLLECTION}), and specifically its pre-aggregated
`alltime-r8.parquet` asset: all-time fire counts summed onto NASA's A5
global grid (not H3; the upstream's own AGENTS.md names the A5 grid) at
resolution 8.

## Why the aggregate, not the raw detections

The raw `detections` table is partitioned by year only, one file per year,
millions of rows worldwide, with no bbox-covering column. Filtering a
single year's file to the Gaza bounding box, with or without an added
`acq_date` range filter, took 75 to 141 seconds in repeated tests, all over
the catalog's roughly 30-second budget. The `alltime-r8.parquet` aggregate
(42 MB, one row per A5 cell, each row carrying its own `bbox` struct that
DuckDB can push a predicate into) answers "how many fires has this area
ever had" in about {p['elapsed']:.1f} seconds. It cannot answer "how many
fires in this one week", because it sums across all time; reach for the
year-partitioned raw table for that, and budget well over a minute for a
bbox-filtered read of it.

## What the recipe found

All-time fire detections in the A5 cells overlapping this catalog's own
`damage-assessments/unosat-gaza-damage` points from {SENSOR_DATE}, in
{p['elapsed']:.1f} seconds:

| Cell (SW corner) | All-time detections | Sum FRP | Damage points in cell |
|---|---|---|---|
{top_md}

## What this must not be used for

This collection carries no data of its own. An all-time fire count in a
cell over Gaza very likely reflects controlled agricultural burning and
other ordinary activity from years before any conflict, not strikes; do
not read a high count as evidence of anything in particular without the
underlying per-detection dates.
"""
    rc.write_reference_readme(CID, body)

    gaza_url = f"{mc.coll_url('unosat-gaza-damage')}/unosat-gaza-damage.parquet"
    agents = f"""# ref-firms

## What this collection carries

Nothing. `mc.has_data("{CID}")` is `False`: this collection's `mode` is
`reference`. The `upstream-data` asset names FIRMS' own all-time A5
resolution-8 aggregate file; this catalog hosts no copy of it.

## The upstream collection

[NASA FIRMS active fire detections]({UPSTREAM_COLLECTION}) (CC0-1.0). The
aggregate asset used here, `alltime-r8.parquet`, has columns `a5_cell`
(UBIGINT), `count` (all-time total), one `count_YYYYMM` column per month
back to 2000-11, `sum_frp`, `max_frp`, `avg_frp`, `geometry` (the A5 cell
polygon) and `bbox` (a struct covering column). Two smaller siblings exist
at resolution 5 (3.3 MB) and a much larger one at resolution 10 (319 MB).

## Why the aggregate, not the raw detections

Tested 2026-12-11: a single year's raw `detections` file, filtered to the
Gaza bbox (`ST_X`/`ST_Y` on the geometry column, no bbox struct available
on this table), took 75 seconds; adding an `acq_date` range filter on top
did not help and the same query took 141 seconds on a repeat run. The
`alltime-r8.parquet` aggregate's own `bbox` struct column lets DuckDB prune
before touching the geometry column at all, which is the entire difference.

## Recipe

Tested against the live upstream aggregate and this catalog's own
published `unosat-gaza-damage`. The `bbox`-struct prefilter on `fires` runs
before `ST_Within`, per the catalog's performance rule.

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

WITH damage AS (
    SELECT event, sensor_date, ST_Centroid(geometry) AS pt
    FROM read_parquet('{gaza_url}')
    WHERE sensor_date = DATE '{SENSOR_DATE}'
), fires AS (
    SELECT count, sum_frp, max_frp, geometry AS cell, bbox
    FROM read_parquet('{UPSTREAM_DATA}')
    WHERE bbox.xmin <= 34.56 AND bbox.xmax >= 34.22
      AND bbox.ymin <= 31.59 AND bbox.ymax >= 31.23
)
SELECT f.bbox, f.count AS alltime_detections, round(f.sum_frp, 1) AS sum_frp,
       count(DISTINCT d.event) AS damage_points_in_cell
FROM fires f
LEFT JOIN damage d
  ON ST_X(d.pt) BETWEEN f.bbox.xmin AND f.bbox.xmax
 AND ST_Y(d.pt) BETWEEN f.bbox.ymin AND f.bbox.ymax
 AND ST_Within(d.pt, f.cell)
GROUP BY 1, 2, 3
ORDER BY damage_points_in_cell DESC LIMIT 20;
```

## Quirks that change a query

- `damage-assessments/unosat-gaza-damage` geometry is `MultiPoint`, not
  `Point`: `ST_Centroid()` is needed before `ST_X`/`ST_Y`/`ST_Within` will
  accept it.
- This file is the A5 grid, not H3. Do not join its `a5_cell` id to an H3
  cell id from `reference/ref-worldpop-h3`; they are different systems
  with different cell boundaries. Join by geometry (as above) if a cross
  reference is needed.
- `count` and `sum_frp` are all-time totals back to 2000-11. They cannot
  be filtered to a single week from this file alone; the per-month
  `count_YYYYMM` columns can narrow a time window without touching the
  raw per-detection table, at the cost of one column per month.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md (reference, no data)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

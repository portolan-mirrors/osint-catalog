# ref-firms

## What this collection carries

Nothing. `mc.has_data("ref-firms")` is `False`: this collection's `mode` is
`reference`. The `upstream-data` asset names FIRMS' own all-time A5
resolution-8 aggregate file; this catalog hosts no copy of it.

## The upstream collection

[NASA FIRMS active fire detections](https://data.source.coop/portolan-mirrors/firms-catalog/detections/collection.json) (CC0-1.0). The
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
    FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-gaza-damage/unosat-gaza-damage.parquet')
    WHERE sensor_date = DATE '2023-11-26'
), fires AS (
    SELECT count, sum_frp, max_frp, geometry AS cell, bbox
    FROM read_parquet('https://data.source.coop/portolan-mirrors/firms-catalog/detections/alltime-r8.parquet')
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

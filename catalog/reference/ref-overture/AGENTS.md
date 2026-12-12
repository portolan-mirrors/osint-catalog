# ref-overture

## What this collection carries

Nothing. `mc.has_data("ref-overture")` is `False`: this collection's `mode` is
`reference`. The `upstream-data` asset names one specific part file of
Overture's own `divisions`/`division` release; this catalog hosts no copy
of it.

## The upstream collection

[Overture Maps: divisions](https://nlebovits.github.io/overture-portolan/divisions/division/collection.json) (ODbL-1.0). `division` is
points: one row per named place (country, region, county, locality,
neighbourhood...), with `names.primary`, `country` (ISO2), `admin_level`,
`subtype`, `population` (present for many but not all rows) and `geometry`.
Country-level region rows (Ukrainian oblasts) have `admin_level = 1` and
`subtype = 'region'`.

## Why not `building` or `division_area`

Tested 2026-12-11, in order of what this builder tried first:

1. `building` (polygons, 512 global part files, no bbox covering column):
   a bbox-struct-prefiltered `count(*)` glob across all 512 files was
   still running after an estimated 7 minutes and was stopped.
2. `division_area` (polygons, 8 global part files, `country`/`admin_level`/
   `class` columns): filtering to Ukraine's 27 `admin_level=1` polygons and
   joining to ucdp-ged by `ST_Within` took 95-191 seconds across repeated
   runs. Fetching just those 27 polygons without any join, selecting only
   `names.primary` and vertex count, took about 30 seconds on its own;
   several of them have `10,000` to `24,000` vertices.
3. `division` (points, **one** global part file, `population` column
   included): the nearest-point join below runs in under 10 seconds.

If a future task needs true point-in-polygon containment against Overture
(not a nearest-point approximation), expect it to cost at least the
95-191 seconds measured for `division_area`, and budget accordingly: do
not assume the fast path this collection uses generalises to polygons.

## Recipe

Tested against the live upstream file and this catalog's own published
`ucdp-ged`. The coordinate-range prefilter on `events` runs before any
spatial function, per the catalog's performance rule.

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SET geometry_always_xy = true;

WITH oblasts AS (
    SELECT names.primary AS oblast_name, population, geometry AS centroid
    FROM read_parquet('https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/release/2026-11-18.0/theme=divisions/type=division/part-00000-042a5a03-8f91-5458-896a-b4ace19097d9-c000.zstd.parquet')
    WHERE country = 'UA' AND admin_level = 1 AND subtype = 'region'
), events AS (
    SELECT event_id, best, geometry
    FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.parquet')
    WHERE country = 'Ukraine'
      AND longitude BETWEEN 22.0 AND 40.3
      AND latitude BETWEEN 44.3 AND 52.5
), ranked AS (
    SELECT e.event_id, e.best, o.oblast_name, o.population,
           row_number() OVER (
               PARTITION BY e.event_id
               ORDER BY ST_Distance_Sphere(e.geometry, o.centroid)
           ) AS rn
    FROM events e, oblasts o
)
SELECT oblast_name, any_value(population) AS population,
       count(*) AS events, sum(best) AS deaths
FROM ranked WHERE rn = 1
GROUP BY 1 ORDER BY 3 DESC LIMIT 20;
```

## Quirks that change a query

- This is nearest-point, not point-in-polygon. Near a border, the result
  can differ from the oblast a reader would draw on a map. Use
  `reference/ref-fieldmaps-admin` instead when polygon-accurate
  containment matters.
- `country` on `division` rows is an ISO2 code (`'UA'`), not the English
  name `ucdp-ged.country` uses (`'Ukraine'`); do not join on `country`
  directly across the two tables.
- Not every `division` row has a `population` value; `any_value()` above
  returns `NULL` when none of the (here, exactly one) matched rows has one.

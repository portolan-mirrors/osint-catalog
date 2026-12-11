# ref-fieldmaps-admin

## What this collection carries

Nothing. `mc.has_data("ref-fieldmaps-admin")` is `False`: this collection's `mode` is
`reference` in tools/sources.d/reference.json. The `upstream-data` asset on
`collection.json` names FieldMaps' own file; this catalog hosts no copy of
it.

## The upstream collection

[FieldMaps: Ukraine (UKR) edge-matched admin boundaries](https://data.source.coop/fieldmaps/subnational/iso3/ukr/collection.json),
part of the [FieldMaps subnational catalog](https://data.source.coop/fieldmaps/subnational/catalog.json)
(ODbL-1.0). Its `adm1_polygons` asset is 27 oblast polygons for
Ukraine, with columns including `adm1_name`, `adm1_pcode`, `adm0_name`,
`area_sqkm` and `geometry`.

## Why not the global file

`global/adm1-polygons` (883 MB, every country) has no row-group pruning by
country: tested 2026-12-11, a Ukraine-filtered point-in-polygon join against
it took 95 seconds. The per-country file at `iso3/ukr` runs the same join in
about 4 seconds. Use the per-country file for any country-specific query;
reach for the global file only when a query genuinely spans several
countries at once, and expect it to be slow.

## Recipe

Tested against the live upstream file and this catalog's own published
`ucdp-ged`. `INSTALL spatial`/`httpfs` are needed for `ST_Within` and for
reading a remote parquet file.

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

WITH oblasts AS (
    SELECT adm1_name, adm1_pcode, geometry
    FROM read_parquet('https://data.source.coop/fieldmaps/subnational/iso3/ukr/adm1_polygons.parquet')
), events AS (
    SELECT event_id, best, geometry
    FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.parquet')
    WHERE country = 'Ukraine'
      AND longitude BETWEEN 22.0 AND 40.3
      AND latitude BETWEEN 44.3 AND 52.5
)
SELECT o.adm1_name, o.adm1_pcode, count(*) AS events, sum(e.best) AS deaths
FROM events e JOIN oblasts o ON ST_Within(e.geometry, o.geometry)
GROUP BY 1, 2 ORDER BY 3 DESC LIMIT 20;
```

## Quirks that change a query

- The longitude/latitude prefilter on `events` runs before `ST_Within`, per
  the catalog's performance rule: never call a spatial predicate without a
  coordinate-range prefilter first.
- `ST_Within` needs both geometries in the same CRS. Both files are CRS84
  (longitude, latitude); do not relabel either as `EPSG:4326`, which swaps
  the axes under `ST_Transform`.
- A handful of `ucdp-ged` events near the coast or a contested boundary can
  fall just outside every oblast polygon (`ST_Within` is strict containment,
  not nearest); such rows are silently dropped by the `JOIN`, not errored.
  Use a `LEFT JOIN` if you need to see them.

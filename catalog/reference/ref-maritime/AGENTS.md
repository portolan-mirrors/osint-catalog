# ref-maritime

## What this collection carries

Nothing. `mc.has_data("ref-maritime")` is `False`: this collection's `mode` is
`reference`. The `upstream-data` asset names maritime-data-catalog's own
UN/LOCODE file; this catalog hosts no copy of it.

## The upstream collection

[maritime-data-catalog: ports/un-locode](https://data.source.coop/portolan-mirrors/maritime-data-catalog/ports/un-locode/collection.json)
(mixed licence: UN/LOCODE itself CC BY 4.0, most coordinates ODbL via
OpenStreetMap/Nominatim; `coordinate_source` on every row records which
applies). `116,095` rows, `17,531` with `is_port = true` (maritime-data-catalog,
verified by DuckDB query 2026-12-12). Columns include
`locode`, `name`, `country`, `iso3`, `is_port`, `longitude`, `latitude`,
`coordinate_source`, `geometry`.

## Why not the EEZ collection

`maritime-zones/marineregions-eez` in the same catalog is **metadata only**
as of 2026-12-11: its own `collection.json` description states the
GeoParquet is built but not published, pending VLIZ's answer on a
redistribution question. There is no data asset there to query. Check the
collection's own description again before relying on this note; if VLIZ
has since answered and the EEZ data is published, a zone-lookup recipe
belongs here instead of (or alongside) the UN/LOCODE one.

## Recipe

Tested against the live upstream file and this catalog's own published
`gur-ports`. The degree-box prefilter on both sides of the join runs
before `ST_Distance_Sphere`, per the catalog's performance rule.

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SET geometry_always_xy = true;

WITH gp AS (
    SELECT port_id, name, country, geometry
    FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/gur-ports.parquet')
    WHERE geometry IS NOT NULL AND is_russian
), lc AS (
    SELECT locode, name, country, geometry
    FROM read_parquet('https://data.source.coop/portolan-mirrors/maritime-data-catalog/ports/un-locode/un-locode.parquet')
    WHERE is_port AND geometry IS NOT NULL
      AND ST_X(geometry) BETWEEN 20 AND 180
      AND ST_Y(geometry) BETWEEN 40 AND 80
), ranked AS (
    SELECT g.port_id, g.name AS gur_name, l.locode, l.name AS locode_name,
           ST_Distance_Sphere(g.geometry, l.geometry) AS dist_m,
           row_number() OVER (
               PARTITION BY g.port_id
               ORDER BY ST_Distance_Sphere(g.geometry, l.geometry)
           ) AS rn
    FROM gp g, lc l
    WHERE ST_X(g.geometry) BETWEEN ST_X(l.geometry) - 0.5 AND ST_X(l.geometry) + 0.5
      AND ST_Y(g.geometry) BETWEEN ST_Y(l.geometry) - 0.5 AND ST_Y(l.geometry) + 0.5
)
SELECT gur_name, locode, locode_name, round(dist_m) AS dist_m
FROM ranked WHERE rn = 1
ORDER BY dist_m LIMIT 20;
```

## Quirks that change a query

- `is_port` on the UN/LOCODE table is UNECE's own function classifier
  decoded to a boolean; it is not the same thing as GUR's `is_russian` on
  `gur-ports`, which is this catalog's own flag.
- A UN/LOCODE row with no coordinate keeps a NULL `geometry`; both sides
  of this join filter `geometry IS NOT NULL` before any spatial predicate.
- `coordinate_source` on the UN/LOCODE table says where that row's
  position came from (UNECE, OpenStreetMap/Nominatim or Wikidata); a large
  `dist_m` can mean GUR and UN/LOCODE disagree, or it can mean the
  UN/LOCODE position itself is low-confidence. Check `coordinate_source`
  before treating a large distance as a GUR data error.

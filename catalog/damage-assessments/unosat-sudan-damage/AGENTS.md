# unosat-sudan-damage

This collection is a `mode: slice` of the upstream Portolan collection
https://data.source.coop/portolan-mirrors/unosat/complex-emergencies/ce20230415sdn/ce20230415sdn-other-polygons/collection.json (upstream id `complex-emergencies/ce20230415sdn/ce20230415sdn-other-polygons`, upstream
`updated` 2026-11-22T09:20:02Z). Rebuild it by reading the upstream's own STAC,
not by hardcoding a file list: `tools/collections/unosat_common.py`'s
`fetch_collection()` does this. There is no `event_code` filter to apply;
the whole upstream collection is this one event.

## Keys

- No single-column primary key. `source_layer` plus the row's position
  within that layer identifies a row, but the upstream does not publish a
  row id.
- This collection carries one UNOSAT event only (CE20230415SDN, El Fasher,
  North Darfur), so there is no `event_code` column to distinguish rows by.

## CRS and geometry

Geometry is MultiPolygon in CRS84 (longitude, latitude), carried from the
upstream with no further geocoding or repair. The file is GeoParquet 2.0,
Hilbert-sorted, with a bbox covering column.

## Quirks that change a query

- There is no `damage_class` column: group by `source_layer`, `source_file`
  or `date` instead, never by a damage severity this collection does not
  carry.
- `date` is the renamed upstream `Date` column (BUILDER_BRIEF.md
  "snake_case column names"); it is the satellite-image date, not an
  assessment-publication date.
- tylertoo writes a DATE column into tiles as a STRING: a style that
  matches `date` compares it to a JSON string, for example `"2024-07-31"`,
  not a date literal.

## Recipes

Every query that needs the spatial extension loads it in its own fence, per
AGENTS.md: a lone `INSTALL spatial; LOAD spatial;` fence runs with no
query, so it returns no rows and fails the doc-query gate.

Reproduce every number in the README:

```sql
INSTALL spatial; LOAD spatial;
SELECT count(*) AS rows,
       sum(CASE WHEN ST_NPoints(geometry) = 0 THEN 1 ELSE 0 END) AS empty_geom,
       count(DISTINCT source_layer) AS layers,
       min(date) AS min_date,
       max(date) AS max_date
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-sudan-damage/unosat-sudan-damage.parquet');
```

Rows by source layer and file, as the README's table does:

```sql
SELECT source_layer, source_file, count(*) AS rows
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-sudan-damage/unosat-sudan-damage.parquet')
GROUP BY ALL ORDER BY rows DESC;
```

Join this slice to `conflict-events/ucdp-candidate`, already built in this
catalog, to answer the catalog's founding question for Sudan: which
recorded conflict events sit near an assessed damage footprint. A
degree-box prefilter keeps this cheap (per AGENTS.md "duckdb-spatial
limits": `ST_DWithin` and the `*_Spheroid` functions are unusable or NaN
here, so this uses a plain coordinate-range prefilter instead of an
unindexed `ST_Intersects` over the full 23,646-row table):

```sql
INSTALL spatial; LOAD spatial;
SELECT u.event_id, u.event_date, count(*) AS nearby_damage_polygons
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/ucdp-candidate.parquet') u
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-sudan-damage/unosat-sudan-damage.parquet') d
  ON u.iso3 = 'SDN'
  AND ST_XMin(d.geometry) BETWEEN ST_X(u.geometry) - 0.05 AND ST_X(u.geometry) + 0.05
  AND ST_YMin(d.geometry) BETWEEN ST_Y(u.geometry) - 0.05 AND ST_Y(u.geometry) + 0.05
GROUP BY ALL
ORDER BY nearby_damage_polygons DESC
LIMIT 10;
```

`ucdp-candidate` is UCDP's rolling near-real-time release and only carries
recent months, so a matched row is recent frontline activity near a site
this slice assessed in 2024, not a report from the same week.

Label lon/lat geometry `'OGC:CRS84'` in `ST_Transform`, never `'EPSG:4326'`,
which swaps the axes.

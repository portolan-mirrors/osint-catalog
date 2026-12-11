# all-conflict-events

## Keys

- `event_id` is this collection's own key, globally unique across the
  merge (verified at build time: count(*) = count(DISTINCT event_id)).
  Join other collections in this catalog on `iso3` and `event_date`/space,
  not on `event_id`: it is not a key any input collection shares.
- `source` names the input collection a row came from, as a `<group>/<id>`
  path (e.g. `conflict-events/ucdp-ged`). Join back to that collection's
  own README/AGENTS.md for its full column set; this collection carries
  only the shared core plus `source` and `event_class`/`event_class_detail`.

## CRS and geometry

Point in CRS84 (longitude, latitude), aliased from each input's own
geometry (every input already publishes CRS84 points). The file is
GeoParquet 2.0, Hilbert-sorted, with a bbox covering column.

`gpio check all` on the published file: Spatial Order Analysis: | ✓ Data appears to be spatially ordered (a typical query reads 4% of the bytes, efficiency 0.98) | Spec Validation: | ✓ 40 checks passed

## Quirks that change a query

- `fatalities` is NULL for every `gdelt/gdelt-conflict-events` row; `sum(fatalities)`
  is already NULL-safe (DuckDB's `sum` ignores NULL), but `avg(fatalities)`
  is not comparable across sources unless filtered to 1 `source` first.
- `source_url` is NULL for every UCDP row (`conflict-events/ucdp-ged`,
  `conflict-events/ucdp-candidate`).
- `geo_precision` can be NULL (carried through from UCDP's own NULL case,
  `where_prec` 5 or 7). Filter `geo_precision IS NOT NULL` before any
  query that assumes one of the 5 catalog tiers.

## Recipes

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
```

Reproduce every number in the README:

```sql
SELECT count(*) AS events,
       count(geometry) AS with_position,
       count(DISTINCT iso3) AS countries,
       min(event_date) AS first_event,
       max(event_date) AS last_event,
       sum(fatalities) AS total_fatalities
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/all-conflict-events/all-conflict-events.parquet');
```

Rows and fatalities by `event_class`:

```sql
SELECT event_class, count(*) AS n, sum(fatalities) AS fatalities
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/all-conflict-events/all-conflict-events.parquet')
GROUP BY 1
ORDER BY 2 DESC;
```

- `armed_conflict`: 564,954 rows
- `coercion_repression`: 178,226 rows
- `one_sided_violence`: 118,366 rows
- `protest_demonstration`: 90,802 rows

Rows by `source`, the 4 inputs this collection merges:

```sql
SELECT source, count(*) AS n, count(geometry) AS with_position
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/all-conflict-events/all-conflict-events.parquet')
GROUP BY 1
ORDER BY 2 DESC;
```

## The catalog's founding question

Which conflict event sat near a shadow-fleet port visit (docs/HANDOFF.md
"Purpose, in one query"). `ST_DWithin` on plain CRS84 points (not the
`_Spheroid` variant, which is unusable in duckdb-spatial per AGENTS.md
"duckdb-spatial limits") is cheap enough here because the `LIMIT` lets
DuckDB stop pulling rows from either side once it has enough; this is not
true of an unindexed spatial join with no `LIMIT` and no filter over
either table's full size, which AGENTS.md's degree-box-prefilter guidance
in the other collections' AGENTS.md files is for.

```sql
INSTALL spatial; LOAD spatial;
SELECT e.source, e.event_date, e.event_class, e.fatalities,
       v.port_name, v.vessel_name
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/all-conflict-events/all-conflict-events.parquet') e
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-port-visits/gur-port-visits.parquet') v
  ON ST_DWithin(e.geometry, v.geometry, 0.1)
WHERE e.geometry IS NOT NULL
ORDER BY e.event_date DESC
LIMIT 10;
```

Label lon/lat geometry `'OGC:CRS84'` in `ST_Transform`, never `'EPSG:4326'`,
which swaps the axes.

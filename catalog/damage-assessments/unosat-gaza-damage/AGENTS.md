# unosat-gaza-damage

This collection is a `mode: slice` of the upstream Portolan collection
https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/collection.json (upstream id `combined/damage-sites`, upstream `updated`
2026-11-22T09:39:07Z). Rebuild or widen it by reading the upstream's own STAC,
not by hardcoding a file list: `tools/collections/unosat_common.py`'s
`fetch_upstream()` does this.

## Keys

- No single-column primary key. `event_code` plus `source_layer` plus the
  row's position within that layer identifies a row, but the upstream does
  not publish a row id.
- `event_code` is UNOSAT's own event code; this slice holds only
  `CE20231007PSE` and `CE20210515PSE`.
- `collection` names the exact upstream per-event collection a row came
  from. Look it up at
  `https://data.source.coop/portolan-mirrors/unosat/complex-emergencies/<event>/<collection>/collection.json`
  for that source's own, uncombined metadata.

## CRS and geometry

Geometry is MultiPoint in CRS84 (longitude, latitude), carried from the
upstream with no further geocoding. The file is GeoParquet 2.0,
Hilbert-sorted, with a bbox covering column. Two rows carry an empty
MultiPoint rather than a null geometry; filter `ST_NPoints(geometry) > 0`.

## Quirks that change a query

- `damage_class` is not normalized across events or exports. Group on
  `damage_class` within one `event_code`, not across this catalog's
  UNOSAT slices.
- `assessment_epoch` is not a date and not comparable across source layers.
- `license` is per row. This slice happens to be entirely CC-BY-SA; do not
  assume that holds for a wider UNOSAT slice built the same way.

## Recipes

Every query that needs the spatial extension loads it in its own fence, per
AGENTS.md: a lone `INSTALL spatial; LOAD spatial;` fence runs with no
query, so it returns no rows and fails the doc-query gate.

Reproduce every number in the README:

```sql
INSTALL spatial; LOAD spatial;
SELECT count(*) AS rows,
       sum(CASE WHEN ST_NPoints(geometry) = 0 THEN 1 ELSE 0 END) AS empty_geom,
       count(DISTINCT event_code) AS events,
       count(DISTINCT source_layer) AS layers,
       min(sensor_date) AS min_date,
       max(sensor_date) AS max_date
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-gaza-damage/unosat-gaza-damage.parquet');
```

Damage class counts per event, as the README's table does:

```sql
SELECT event_code, damage_class, damage_class_code, count(*) AS rows
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-gaza-damage/unosat-gaza-damage.parquet')
GROUP BY ALL ORDER BY event_code, rows DESC;
```

Join this slice to `conflict-events/ucdp-candidate`, already built in this
catalog, to answer the catalog's founding question for Gaza: which recorded
conflict events sit near an assessed damage site. A degree-box prefilter
keeps this cheap (per AGENTS.md "duckdb-spatial limits": `ST_DWithin` and
the `*_Spheroid` functions are unusable or NaN here, so this uses a plain
coordinate-range prefilter instead of an unindexed `ST_Intersects` over the
full 804,562-row table):

```sql
INSTALL spatial; LOAD spatial;
SELECT u.event_id, u.event_date, u.source_headline,
       count(*) AS nearby_damage_points
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/ucdp-candidate.parquet') u
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-gaza-damage/unosat-gaza-damage.parquet') d
  ON u.iso3 = 'ISR'
  AND d.event_code = 'CE20231007PSE'
  AND ST_XMin(d.geometry) BETWEEN ST_X(u.geometry) - 0.01 AND ST_X(u.geometry) + 0.01
  AND ST_YMin(d.geometry) BETWEEN ST_Y(u.geometry) - 0.01 AND ST_Y(u.geometry) + 0.01
GROUP BY ALL
ORDER BY nearby_damage_points DESC
LIMIT 20;
```

UCDP Candidate codes Gaza Strip locations under `iso3 = 'ISR'`, not `PSE`;
confirmed by querying the published file directly (no `PSE` rows exist in
`ucdp-candidate` at all). `ucdp-candidate` is UCDP's rolling near-real-time
release and only carries recent months, so it will not have a row from the
7 October 2023 start of this event; the query above finds later UCDP rows
that still sit inside this slice's Gaza Strip extent.

The upstream UNOSAT subcatalog also publishes a Gaza damage-area polygon
layer for `CE20231007PSE` that this slice does not carry (see "Quirks"
above); `ST_Intersects` against it over the full 804,562-row table is
correct but slow without a spatial index, so it is not given as a tested
recipe here.

Label lon/lat geometry `'OGC:CRS84'` in `ST_Transform`, never `'EPSG:4326'`,
which swaps the axes.

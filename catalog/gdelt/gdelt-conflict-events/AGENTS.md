# gdelt-conflict-events

## Keys

- `event_id` is GDELT's `GlobalEventID`. Unique within this build; not
  guaranteed stable across the GDELT 1.0/2.0 boundary (Event Codebook V2.0).
- No join key to `gdelt-events` or `gdelt-mentions` is published yet; both
  are tracked by issue #1. When `gdelt-mentions` is built, it joins on
  `event_id` = `GlobalEventID`.

## CRS and geometry

Geometry is a single Point per event in CRS84 (longitude, latitude), from
GDELT's `ActionGeo_Long`/`ActionGeo_Lat`. Every row in this collection has a
position: rows GDELT did not geolocate are dropped at build time (the
dossier's build design in docs/research/gdelt.md, not the catalog's general
"keep every row, NULL geometry" rule). The file is GeoParquet 2.0,
Hilbert-sorted, with a bbox covering column.

`gpio check all` on the published file: `Spatial Order Analysis: | ✓ Data appears to be spatially ordered (a typical query reads 7% of the bytes, efficiency 0.97) | Spec Validation: | ✓ 40 checks passed`

## Quirks that change a query

- `fatalities` is always NULL. GDELT has no fatality count.
- `geo_precision` of `country` or `adm1` means the point is a centroid, not
  a real location. Filter `geo_precision = 'locality'` for anything that
  needs a real place, and even then GDELT's "locality" is a landmark
  centroid, not a surveyed point.
- `goldstein_scale` and `quad_class_desc` are constants per CAMEO code, not
  a measure of any one event's actual severity (Event Codebook V2.0).
- This build covers 20261101000000 to 20261211190000 only. A query against
  "the GDELT archive" that assumes 2015-present coverage will silently
  under-count; check `min(event_date)`/`max(event_date)` first.

## Recipes

Every query below was run against the published file at build time.

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
```

Reproduce the headline numbers in the README:

```sql
SELECT count(*) AS events,
       count(DISTINCT iso3) AS iso3_countries,
       min(event_date) AS first_date,
       max(event_date) AS last_date,
       round(avg(goldstein_scale), 2) AS mean_goldstein
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/gdelt/gdelt-conflict-events/gdelt-conflict-events.parquet');
```

CAMEO root code breakdown:

```sql
SELECT event_root_code, event_root_desc, count(*) AS n
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/gdelt/gdelt-conflict-events/gdelt-conflict-events.parquet')
GROUP BY 1, 2 ORDER BY n DESC;
```

Geo precision, as a share of all rows:

```sql
SELECT geo_precision, count(*) AS n,
       round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS pct
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/gdelt/gdelt-conflict-events/gdelt-conflict-events.parquet')
GROUP BY 1 ORDER BY n DESC;
```

Countries with the most events and their mean tone, for a map legend or a
table:

```sql
SELECT iso3, count(*) AS events, round(avg(avg_tone), 1) AS mean_tone
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/gdelt/gdelt-conflict-events/gdelt-conflict-events.parquet')
WHERE iso3 IS NOT NULL
GROUP BY 1 ORDER BY events DESC LIMIT 15;
```

The catalog's founding question joins this collection to GUR's shadow-fleet
port visits by distance once both are built in the same area. Use a degree
box with `ST_Distance_Sphere` for a real distance; `ST_Distance_Spheroid`
returns NaN in duckdb-spatial and `ST_DWithin_Spheroid` is unusable. Label
lon/lat geometry `'OGC:CRS84'` in `ST_Transform`, never `'EPSG:4326'`, which
swaps the axes. No other collection in this catalog is built yet to run
that join against; `gur-ports` in `shadow-fleet-sanctions` has the same
pattern already tested.

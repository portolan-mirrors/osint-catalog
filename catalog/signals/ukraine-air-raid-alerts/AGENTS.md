# ukraine-air-raid-alerts

## 3 assets, read this first

- `data` (the `data` asset, tiled and styled): 1 row per oblast, all-time
  totals, with the Fieldmaps ADM1 polygon. File: `ukraine-air-raid-alerts.parquet`.
- `monthly-alerts`: 1 row per oblast x calendar month, no geometry. File:
  `ukraine-air-raid-alerts-monthly.parquet`.
- `raw-alerts`: 1 row per alert interval, exactly as the source published
  it, no geometry. File: `ukraine-air-raid-alerts-raw.parquet`.

## Keys

- `oblast` is the join key across all 3 assets (the source's own spelling,
  e.g. 'Vinnytska oblast', 'Kyiv City'). `adm1_pcode` on `data` is the
  Fieldmaps pcode (e.g. 'UKR.002'); `monthly-alerts` and `raw-alerts` carry
  no pcode, join by `oblast` text.
- No single-column primary key on `raw-alerts`. A row is unique in practice
  by `(oblast, raion, hromada, level, started_at)` but this is not enforced.

## CRS and geometry

`data` is GeoParquet 2.0, Hilbert-sorted, CRS84 (longitude, latitude), with a
bbox covering column. Geometry is always the oblast's own ADM1 polygon; see
the README "Geometry: oblast only, never finer". `monthly-alerts` and
`raw-alerts` carry no geometry column at all.

## Quirks that change a query

- Do not sum `alerts_oblast_level` + `alerts_raion_level` +
  `alerts_hromada_level`: they overlap (see README Quirks).
- `started_at` and `finished_at` are UTC, stored as plain TIMESTAMP (no
  offset suffix); the source itself states "all times are in UTC".
- `alert_level` is NULL on the large majority of `raw-alerts` rows (every
  one before September 2026).
- `duration_hours` on `raw-alerts` can be very large for a frontline
  hromada or raion (see README Quirks); do not assume a capped range.

## Recipes

Every query below was run against the published files at build time.

Reproduce the oblast totals in the README:

```sql
SELECT oblast, alerts_oblast_level, hours_oblast_level,
       alerts_raion_level, alerts_hromada_level, alerts_red, alerts_yellow
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/signals/ukraine-air-raid-alerts/ukraine-air-raid-alerts.parquet')
ORDER BY hours_oblast_level DESC;
```

Monthly time series for 1 oblast, joined back to its polygon:

```sql
INSTALL spatial; LOAD spatial;
SELECT m.year_month, m.alerts_oblast_level, m.hours_oblast_level, d.geometry
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/signals/ukraine-air-raid-alerts/ukraine-air-raid-alerts-monthly.parquet') m
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/signals/ukraine-air-raid-alerts/ukraine-air-raid-alerts.parquet') d USING (oblast)
WHERE m.oblast = 'Kharkivska oblast'
ORDER BY m.year_month;
```

Every raid alert for 1 raion, from the raw table (no geometry; `raion` is
text, matched exactly as published):

```sql
SELECT oblast, raion, hromada, level, started_at, finished_at,
       duration_hours, alert_level
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/signals/ukraine-air-raid-alerts/ukraine-air-raid-alerts-raw.parquet')
WHERE raion = 'Kharkivskyi raion'
ORDER BY started_at DESC
LIMIT 20;
```

Label lon/lat geometry `'OGC:CRS84'` in any `ST_Transform`, never
`'EPSG:4326'`, which swaps the axes.

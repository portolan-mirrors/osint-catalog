# views-forecasts

**Forecast data, not observed events.** Read docs/HANDOFF.md and this
collection's README before querying: every row is a VIEWS model
prediction for a future month, never a reported incident.

## Rebuild

`tools/collections/build_views-forecasts.py` downloads
`https://viewsforecasting.org/wp-content/uploads/2026/11/fatalities003_2026_10_t01_pgm.csv` (VIEWS run
`fatalities003_2026_10_t01`, the current dataset named on
https://viewsforecasting.org/data/ as of 2026-12-11) and joins it to
`conflict-events/priogrid-cells` (`staging/publish/conflict-events/
priogrid-cells/priogrid-cells.parquet`) on `pg_id` = `gid`. Build
`priogrid-cells` first if that file does not exist yet.

## Keys

- `priogrid_gid` + `month_id` together identify a row: one PRIO-GRID cell,
  one forecast month. `priogrid_gid` alone repeats 36 times
  (once per forecast month); `month_id` alone repeats 13,110
  times (once per cell).
- `priogrid_gid` joins to `conflict-events/priogrid-cells`'s `gid`, and to
  the `priogrid_gid` column UCDP's GED, Candidate and VPP collections
  already carry.

## CRS and geometry

Geometry is the PRIO-GRID cell Polygon in CRS84 (longitude, latitude),
joined from `priogrid-cells`, not recomputed. GeoParquet 2.0,
Hilbert-sorted, with a bbox covering column.

## Quirks that change a query

- `month_id` is VIEWS' own month index (1980-01 = 1), not a step-ahead
  count. `forecast_date` decodes it; always filter and group on
  `forecast_date`, not raw `month_id`, unless reproducing a VIEWS query
  exactly.
- `main_dich`'s "dich" name is historical (dichotomous); the column itself
  is a continuous 0-1 probability, not a 0/1 flag, and its definition at
  this `pgm` grain is "at least 1 battle-related death", not the 25-death
  threshold VIEWS uses at the `cm` (country-month) grain. See COLUMNS in
  the builder for the exact codebook quote.
- tylertoo writes a DATE column into tiles as a STRING: a style that
  matches `forecast_date` compares it to a JSON string, e.g.
  `"2026-11-01"`, not a date literal.
- This collection has no `event_id`, `event_date`, `iso3`, `geo_precision`
  or `fatalities` column. It deliberately does not carry AGENTS.md's
  shared event core: that core is for observed events, and every row here
  is a forecast.

## Recipes

Reproduce every number in the README:

```sql
INSTALL spatial; LOAD spatial;
SELECT count(*) AS rows,
       count(DISTINCT priogrid_gid) AS cells,
       count(DISTINCT month_id) AS months,
       min(forecast_date) AS min_date, max(forecast_date) AS max_date,
       min(main_mean) AS min_mean, max(main_mean) AS max_mean, avg(main_mean) AS avg_mean,
       min(main_dich) AS min_dich, max(main_dich) AS max_dich
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/views-forecasts/views-forecasts.parquet');
```

The join-rate check this builder runs before publishing (every VIEWS cell
id against `priogrid-cells`):

```sql
INSTALL spatial; LOAD spatial;
WITH v AS (SELECT DISTINCT priogrid_gid FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/views-forecasts/views-forecasts.parquet'))
SELECT count(*) AS views_cells,
       count(g.gid) AS matched_cells
FROM v LEFT JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/priogrid-cells/priogrid-cells.parquet') g ON v.priogrid_gid = g.gid;
```

Join to UCDP's events to see predicted vs. reported violence for the same
cell and a similar month (UCDP Candidate's rolling release overlaps the
start of VIEWS' forecast window where UCDP has not yet finalized the
month; the comparison is illustrative, not a validation of either source):

```sql
INSTALL spatial; LOAD spatial;
SELECT f.priogrid_gid, f.forecast_date, f.main_mean, f.main_dich,
       count(u.event_id) AS ucdp_candidate_events_same_cell_recent_months
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/views-forecasts/views-forecasts.parquet') f
LEFT JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/ucdp-candidate.parquet') u
  ON u.priogrid_gid = f.priogrid_gid
WHERE f.main_dich > 0.5
GROUP BY ALL
ORDER BY f.main_mean DESC
LIMIT 10;
```

Label lon/lat geometry `'OGC:CRS84'` in `ST_Transform`, never `'EPSG:4326'`,
which swaps the axes.

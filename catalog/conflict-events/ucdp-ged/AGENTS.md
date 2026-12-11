# ucdp-ged

## Keys

- `id` is UCDP's own event primary key, stable across dataset versions
  (UCDP's codebook: use `id`, not `relid`, for persistent identification).
- `event_id` = `'ucdp-ged-' || id`, this catalog's cross-collection key for
  the shared conflict-events core (AGENTS.md "The shared event core").
- `conflict_new_id` and `dyad_new_id` join to UCDP's other conflict- and
  dyad-level datasets (not built in this catalog; see the group README).

## CRS and geometry

Geometry is a single Point per event in CRS84 (longitude, latitude), built
from `latitude`/`longitude`. The file is GeoParquet 2.0, Hilbert-sorted,
with a bbox covering column.

`gpio check all` on the published file: Spatial Order Analysis: | ✓ Data appears to be spatially ordered (a typical query reads 12% of the bytes, efficiency 0.92) | Spec Validation: | ✓ 40 checks passed

## Quirks that change a query

- `geo_precision` is NULL for `where_prec` 5 and 7. Filter
  `geo_precision IS NOT NULL` before any query that assumes one of the
  five catalog tiers.
- `fatalities` (= `best`) is UCDP's most likely estimate, not a verified
  count. `high` and `low` bound it.
- `source_url` is always NULL in this collection; there is nothing to
  dereference.
- `country` is UCDP's own naming, not ISO. Join on `iso3`, not `country`,
  when joining to another collection in this catalog.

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
       count(DISTINCT conflict_new_id) AS conflicts,
       min(event_date) AS first_event,
       max(event_date) AS last_event,
       sum(fatalities) AS total_fatalities
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.parquet');
```

Rows per `where_prec` code and the `geo_precision` it maps to:

```sql
SELECT where_prec, geo_precision, count(*) AS n
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.parquet')
GROUP BY 1, 2
ORDER BY 1;
```

- `where_prec` 1: exact (194,544 rows)
- `where_prec` 2: locality (101,236 rows)
- `where_prec` 3: adm2 (59,437 rows)
- `where_prec` 4: adm1 (38,531 rows)
- `where_prec` 5: NULL (linear feature or fuzzy polygon) (18,645 rows)
- `where_prec` 6: country (5,309 rows)
- `where_prec` 7: NULL (at sea or in the air) (266 rows)

Events by type of violence. The column holds the short label, and
UCDP's own definition is in the column description in collection.json:

```sql
SELECT type_of_violence, any_value(type_of_violence_desc) AS label,
       count(*) AS n, sum(fatalities) AS fatalities
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.parquet')
GROUP BY 1
ORDER BY 1;
```

The catalog's founding question joins this collection to a shadow-fleet
port visit by location and date:

```sql
INSTALL spatial; LOAD spatial;
SELECT e.event_id, e.event_date, e.fatalities, e.country
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.parquet') e
WHERE e.geometry IS NOT NULL
  AND e.event_date >= DATE '2025-01-01'
ORDER BY e.event_date DESC
LIMIT 10;
```

Use a degree box with `ST_Distance_Sphere` for a real distance join to a
point collection in this catalog (for example GUR port visits, once both
are published): `ST_Distance_Spheroid` returns NaN in duckdb-spatial and
`ST_DWithin_Spheroid` is unusable. Label lon/lat geometry `'OGC:CRS84'` in
`ST_Transform`, never `'EPSG:4326'`, which swaps the axes.

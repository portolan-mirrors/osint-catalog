# ucdp-violent-political-protest

## Keys

- `id` is UCDP's own event primary key, stable across dataset versions.
- `event_id` = `'ucdp-violent-political-protest-' || id`, this catalog's cross-collection key for
  the shared conflict-events core (AGENTS.md "The shared event core").
  Because this collection prefixes its own collection id, the same UCDP
  `id` number in `ucdp-ged` or `ucdp-candidate` never collides with this
  collection's `event_id`.
- `conflict_new_id` and `dyad_new_id` join to UCDP's other conflict- and
  dyad-level VPP tables (not built in this catalog).

## CRS and geometry

Geometry is a single Point per event in CRS84 (longitude, latitude), built
from `latitude`/`longitude`. The file is GeoParquet 2.0, Hilbert-sorted,
with a bbox covering column.

`gpio check all` on the published file: Spatial Order Analysis: | ℹ️  Spatial ordering not judged: this file has 1 row group. gpio checks spatial order from row-group statistics only from 8 row groups; a conformance validator such as rashid judges smaller files by their rows | Row groups: 1 | A typical query reads 100% of the bytes (efficiency undefined, area sum 1.00) | Spec Validation: | ✓ 40 checks passed

## Quirks that change a query

- `type_of_violence` is always 4 in this collection (never 1, 2 or 3): do
  not assume the 3-way split `ucdp-ged`/`ucdp-candidate` use applies here.
- `geo_precision` is NULL for `where_prec` 5 (this release has no code 7).
  Filter `geo_precision IS NOT NULL` before any query that assumes one of
  the five catalog tiers.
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
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-violent-political-protest/ucdp-violent-political-protest.parquet');
```

Rows per `where_prec` code and the `geo_precision` it maps to:

```sql
SELECT where_prec, geo_precision, count(*) AS n
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-violent-political-protest/ucdp-violent-political-protest.parquet')
GROUP BY 1, 2
ORDER BY 1;
```

- `where_prec` 1: exact (1,068 rows)
- `where_prec` 2: locality (172 rows)
- `where_prec` 3: adm2 (34 rows)
- `where_prec` 4: adm1 (59 rows)
- `where_prec` 5: NULL (linear feature or fuzzy polygon) (27 rows)
- `where_prec` 6: country (69 rows)

The 10 largest VPP conflicts by event count, matching the `top-conflicts`
style's legend:

```sql
SELECT conflict_name, count(*) AS n, sum(fatalities) AS fatalities
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-violent-political-protest/ucdp-violent-political-protest.parquet')
GROUP BY 1
ORDER BY n DESC
LIMIT 10;
```

Confirm this collection never overlaps `ucdp-ged` on `type_of_violence`
(the quirk above, checked live rather than assumed):

```sql
SELECT (SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.parquet')
        WHERE type_of_violence = 4) AS ged_rows_coded_as_vpp;
```

Use a degree box with `ST_Distance_Sphere` for a real distance join to a
point collection in this catalog: `ST_Distance_Spheroid` returns NaN in
duckdb-spatial and `ST_DWithin_Spheroid` is unusable. Label lon/lat
geometry `'OGC:CRS84'` in `ST_Transform`, never `'EPSG:4326'`, which swaps
the axes.

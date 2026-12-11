# ucdp-candidate

## Keys

- `id` is UCDP's own event primary key. In the Candidate feed it is not
  yet guaranteed stable the way the annual GED's `id` is: a row under
  review can be revised or dropped before the next annual release.
- `event_id` = `'ucdp-candidate-' || id`, this catalog's cross-collection key for
  the shared conflict-events core (AGENTS.md "The shared event core").
  Because `ucdp-ged` and `ucdp-candidate` each prefix their own collection
  id, the same UCDP `id` number in both collections never collides.

## CRS and geometry

Geometry is a single Point per event in CRS84 (longitude, latitude), built
from `latitude`/`longitude`. The file is GeoParquet 2.0, Hilbert-sorted,
with a bbox covering column.

`gpio check all` on the published file: Spatial Order Analysis: | ℹ️  Spatial ordering not judged: this file has 1 row group. gpio checks spatial order from row-group statistics only from 8 row groups; a conformance validator such as rashid judges smaller files by their rows | Row groups: 1 | A typical query reads 100% of the bytes (efficiency undefined, area sum 1.00) | Spec Validation: | ✓ 40 checks passed

## Quirks that change a query

- `code_status` is not always 'Clear' here, unlike in `ucdp-ged`. Filter
  on it explicitly when a query needs only fully-coded rows.
- `geo_precision` is NULL for `where_prec` 5 and 7. Filter
  `geo_precision IS NOT NULL` before any query that assumes one of the
  five catalog tiers.
- `fatalities` (= `best`) is UCDP's most likely estimate, not a verified
  count.
- `source_url` is always NULL; there is nothing to dereference.
- `country` is UCDP's own naming, not ISO. Join on `iso3`, not `country`.
- A rebuild replaces this collection's Parquet wholesale (UCDP's monthly
  file is a full snapshot, not a delta); do not assume an `event_id` seen
  in one build of this collection survives into the next.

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
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/ucdp-candidate.parquet');
```

Rows per `code_status`, the preliminary-review breakdown:

```sql
SELECT code_status, count(*) AS n
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/ucdp-candidate.parquet')
GROUP BY 1
ORDER BY n DESC;
```

Rows per `where_prec` code and the `geo_precision` it maps to:

```sql
SELECT where_prec, geo_precision, count(*) AS n
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/ucdp-candidate.parquet')
GROUP BY 1, 2
ORDER BY 1;
```

- `where_prec` 1: exact (1,293 rows)
- `where_prec` 2: locality (543 rows)
- `where_prec` 3: adm2 (307 rows)
- `where_prec` 4: adm1 (110 rows)
- `where_prec` 5: NULL (linear feature or fuzzy polygon) (152 rows)
- `where_prec` 6: country (12 rows)
- `where_prec` 7: NULL (at sea or in the air) (1 rows)

Only 'Clear' events, joined against the annual GED on country to see
whether the same place has prior history there:

```sql
SELECT c.event_id, c.event_date, c.country, c.fatalities,
       (SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.parquet') g
        WHERE g.iso3 = c.iso3) AS prior_ged_events_in_country
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/ucdp-candidate.parquet') c
WHERE c.code_status = 'Clear'
ORDER BY c.event_date DESC
LIMIT 10;
```

Use a degree box with `ST_Distance_Sphere` for a real distance join to a
point collection in this catalog: `ST_Distance_Spheroid` returns NaN in
duckdb-spatial and `ST_DWithin_Spheroid` is unusable. Label lon/lat
geometry `'OGC:CRS84'` in `ST_Transform`, never `'EPSG:4326'`, which swaps
the axes.

# crowd-counting-consortium

## Keys

- `event_id` is this catalog's own sequential id, not a producer key. See
  its column description in collection.json for exactly how it is built
  and why it is not stable across a rebuild.
- `macroevent`, where not NULL, links a counter-protest to the protest it
  countered: join 2 or more rows on this column directly.

## CRS and geometry

Geometry is a single Point per event in CRS84 (longitude, latitude), built
from `lat`/`lon`, a locality (city/town) centroid -- never an address or
landmark, even where `location` names one; see the README. 0
row(s) in this release carry no coordinate at all and keep a NULL
geometry, per this catalog's "keep every source row" rule. The file is
GeoParquet 2.0, Hilbert-sorted, with a bbox covering column.

`gpio check all` on the published file: Spatial Order Analysis: | ℹ️  Spatial ordering not judged: this file has 4 row groups. gpio checks spatial order from row-group statistics only from 8 row groups; a conformance validator such as rashid judges smaller files by their rows. Smaller row groups (--row-group-size, 2,048 minimum) would let gpio judge it | Row groups: 4 | A typical query reads 42% of the bytes (efficiency 0.80, area sum 0.61) | Spec Validation: | ✓ 40 checks passed

## Quirks that change a query

- `geo_precision` is always `'locality'`: there is no `exact`-precision
  row to filter for in this collection.
- `fatalities` undercounts a row whose `participant_deaths` or
  `police_deaths` holds unparseable free text instead of a number
  (13 row(s) in this release). Filter
  `try_cast(participant_deaths AS DOUBLE) IS NULL AND participant_deaths
  IS NOT NULL` (and the same for `police_deaths`) to find them directly.
- `iso3` is built from `state`, not `resolved_state`; the latter has known
  geocoding glitches for Puerto Rico and US Virgin Islands rows (see the
  README).
- `event_type`, `organizations`, `participants`, `notables`, `targets`,
  `issue_tags_summary`, `issue_tags_verbatim` and `issues` are
  semicolon-separated lists in a single VARCHAR column, not an array;
  split on `;` to iterate the individual values.

## Recipes

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
```

Reproduce every number in the README:

```sql
SELECT count(*) AS events,
       count(geometry) AS with_position,
       count(DISTINCT state) AS states,
       min(event_date) AS first_event,
       max(event_date) AS last_event,
       sum(fatalities) AS total_fatalities,
       count(*) FILTER (WHERE fatalities > 0) AS fatal_rows
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/crowd-counting-consortium/crowd-counting-consortium.parquet');
```

Events by political valence:

```sql
SELECT valence_label, count(*) AS n
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/crowd-counting-consortium/crowd-counting-consortium.parquet')
GROUP BY 1
ORDER BY n DESC;
```

Rows where `participant_deaths` or `police_deaths` holds non-numeric free
text, the exact quirk the README's "Quirks" section names:

```sql
SELECT event_id, event_date, locality, state, participant_deaths, police_deaths
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/crowd-counting-consortium/crowd-counting-consortium.parquet')
WHERE (participant_deaths IS NOT NULL
       AND try_cast(participant_deaths AS DOUBLE) IS NULL)
   OR (police_deaths IS NOT NULL
       AND try_cast(police_deaths AS DOUBLE) IS NULL);
```

Use a degree box with `ST_Distance_Sphere` for a real distance join to a
point collection in this catalog: `ST_Distance_Spheroid` returns NaN in
duckdb-spatial and `ST_DWithin_Spheroid` is unusable. Label lon/lat
geometry `'OGC:CRS84'` in `ST_Transform`, never `'EPSG:4326'`, which swaps
the axes.

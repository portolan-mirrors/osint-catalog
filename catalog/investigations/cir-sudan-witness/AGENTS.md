# cir-sudan-witness

## Keys

- `entry_number` is CIR's own record id (e.g. `SUW1436`) and the natural key.
  0 of 2162 rows share a value with another row (verified at
  build time: `count(*) - count(DISTINCT entry_number)` over the published
  file).

## CRS and geometry

Geometry is a single Point per row in CRS84 (longitude, latitude), built
from the source's `D_Latitude`/`D_Longitude` fields (renamed `latitude` and
`longitude`). The file is GeoParquet 2.0, Hilbert-sorted, with a bbox
covering column. A record at latitude 0, longitude 0, or missing either
coordinate, gets NULL geometry; 0 rows hit this in the
current build.

## Safety: `description`

`description` is CIR's free text and may name individuals. This catalog does
not parse, enrich, geocode, cross-reference or index it, and holds no column
derived from the people it may name. Do not build one on top of this file
either. See the README "What this must not be used for".

## Quirks that change a query

- `forms_of_violence`, `harm_to_persons` and `location_status` can hold more
  than one CIR category, comma-joined as plain text (not a Parquet LIST).
  Split on comma to count by category; see the recipe below.
- `entry_number` can repeat (see Keys); a `GROUP BY entry_number` can
  undercount or merge distinct incidents.
- There is no `fatalities` column. CIR's export gives `harm_to_persons`
  categories (e.g. `Death`, `Physical Harm & Injury`), not a count.
- This collection covers `SUW_Incidents` only, not CIR's separate
  `Fires_Sudan` layer (different schema, not mirrored here).

## Recipes

Every query below was run against the published file at build time.

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
SET geometry_always_xy = true;
```

Reproduce every number in the README:

```sql
SELECT count(*) AS incidents,
       count(geometry) AS with_position,
       count(DISTINCT entry_number) AS distinct_entries,
       min(verified_date) AS earliest,
       max(verified_date) AS latest,
       sum(CASE WHEN airstrike THEN 1 ELSE 0 END) AS airstrikes,
       sum(CASE WHEN latitude = 0 AND longitude = 0 THEN 1 ELSE 0 END) AS null_island
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/investigations/cir-sudan-witness/cir-sudan-witness.parquet');
```

Count incidents by form of violence (splitting the comma-joined text):

```sql
SELECT trim(value) AS form_of_violence, count(*) AS incidents
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/investigations/cir-sudan-witness/cir-sudan-witness.parquet'), UNNEST(string_split(forms_of_violence, ',')) AS t(value)
WHERE forms_of_violence IS NOT NULL
GROUP BY 1
ORDER BY incidents DESC;
```

Incidents recorded just across a neighbouring border, not in Sudan itself
(this build carries 0 rows at latitude 0, longitude 0; a future build
should still check for Null Island the same way bellingcat-ukraine-civilian-harm
does, with `WHERE latitude = 0 AND longitude = 0`):

```sql
SELECT entry_number, verified_date, country, city
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/investigations/cir-sudan-witness/cir-sudan-witness.parquet')
WHERE country IS NOT NULL AND country != 'Sudan'
ORDER BY verified_date;
```

Join to another collection in this catalog: incidents within 25 km of a
UCDP GED event in the same week
([conflict-events/ucdp-ged](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/collection.json)
if built). `ST_Distance_Spheroid` and `ST_DWithin_Spheroid` are unusable in
duckdb-spatial (both return NaN or fail), so this prefilters with a degree
box and then measures with `ST_Distance_Sphere`. `ST_Transform` labels
lon/lat `'OGC:CRS84'`, never `'EPSG:4326'`, which swaps the axes:

```sql
INSTALL spatial; LOAD spatial;
SET geometry_always_xy = true;
SELECT c.entry_number, c.verified_date, c.map_category,
       round(ST_Distance_Sphere(c.geometry, g.geometry), 0) AS metres
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/investigations/cir-sudan-witness/cir-sudan-witness.parquet') c
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.parquet') g
  ON ST_X(g.geometry) BETWEEN ST_X(c.geometry) - 0.25 AND ST_X(c.geometry) + 0.25
 AND ST_Y(g.geometry) BETWEEN ST_Y(c.geometry) - 0.25 AND ST_Y(c.geometry) + 0.25
 AND abs(date_diff('day', c.verified_date, g.event_date)) <= 7
WHERE ST_Distance_Sphere(c.geometry, g.geometry) <= 25000
ORDER BY metres
LIMIT 20;
```

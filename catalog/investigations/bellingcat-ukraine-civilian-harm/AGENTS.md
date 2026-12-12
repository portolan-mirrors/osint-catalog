# bellingcat-ukraine-civilian-harm

## Keys

- There is no declared primary key. `id` is Bellingcat's own record id, but
  3 of 2517 rows share an id with another row that has a
  different date or description (verified at build time: `count(*) -
  count(DISTINCT id)` over the published file). Treat a row as the unit,
  not `id` alone.

## CRS and geometry

Geometry is a single Point per row in CRS84 (longitude, latitude), built
from the source's `latitude` and `longitude` fields. The file is
GeoParquet 2.0, Hilbert-sorted, with a bbox covering column. Every row in
this build carries a position; a future record with no coordinate would
keep a NULL geometry rather than being dropped.

## Safety: `description`

`description` is Bellingcat's free text and may name individuals. This
catalog does not parse, enrich, geocode, cross-reference or index it, and
holds no column derived from the people it may name. Do not build one on
top of this file either. See the README "What this must not be used for".

## Quirks that change a query

- `impact`, `weapon_system` and `sources` are JSON array text, not native
  Parquet lists. Use `from_json(col, '["VARCHAR"]')` in DuckDB (shown
  below) or `json.loads` in Python before filtering a value inside them.
- `id` repeats on a few rows (see Keys). A `GROUP BY id` undercounts
  incidents.
- There is no `fatalities` column. Bellingcat's export does not carry one.
- 2 rows have `latitude = 0 AND longitude = 0`. Filter
  these out of any spatial query or map; see the recipe below.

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
       count(DISTINCT id) AS distinct_ids,
       min(date) AS earliest,
       max(date) AS latest,
       sum(CASE WHEN graphic THEN 1 ELSE 0 END) AS flagged_graphic,
       sum(CASE WHEN location IS NULL THEN 1 ELSE 0 END) AS no_location
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/investigations/bellingcat-ukraine-civilian-harm/bellingcat-ukraine-civilian-harm.parquet');
```

Find the Null Island rows, to exclude from a map or a spatial join:

```sql
SELECT id, date, location
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/investigations/bellingcat-ukraine-civilian-harm/bellingcat-ukraine-civilian-harm.parquet')
WHERE latitude = 0 AND longitude = 0;
```

Unnest `impact` to count incidents by what was damaged:

```sql
SELECT value AS impact, count(*) AS incidents
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/investigations/bellingcat-ukraine-civilian-harm/bellingcat-ukraine-civilian-harm.parquet'), UNNEST(from_json(impact, '["VARCHAR"]')) AS t(value)
GROUP BY value
ORDER BY incidents DESC;
```

Join to another collection in this catalog: incidents within 25 km of a
port GUR connects to a sanctioned vessel
([shadow-fleet-sanctions/gur-ports](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/collection.json)).
`ST_Distance_Spheroid` and `ST_DWithin_Spheroid` are unusable in
duckdb-spatial (both return NaN or fail), so this prefilters with a degree
box and then measures with `ST_Distance_Sphere`. `ST_Transform` labels
lon/lat `'OGC:CRS84'`, never `'EPSG:4326'`, which swaps the axes:

```sql
INSTALL spatial; LOAD spatial;
SET geometry_always_xy = true;
SELECT b.id, b.date, b.location, p.name AS nearest_port, p.country,
       round(ST_Distance_Sphere(b.geometry, p.geometry), 0) AS metres
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/investigations/bellingcat-ukraine-civilian-harm/bellingcat-ukraine-civilian-harm.parquet') b
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/gur-ports.parquet') p
  ON NOT (b.latitude = 0 AND b.longitude = 0)
 AND p.geometry IS NOT NULL
 AND ST_X(p.geometry) BETWEEN ST_X(b.geometry) - 0.5 AND ST_X(b.geometry) + 0.5
 AND ST_Y(p.geometry) BETWEEN ST_Y(b.geometry) - 0.5 AND ST_Y(b.geometry) + 0.5
WHERE ST_Distance_Sphere(b.geometry, p.geometry) <= 25000
ORDER BY metres
LIMIT 20;
```

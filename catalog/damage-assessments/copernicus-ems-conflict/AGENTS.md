# copernicus-ems-conflict

## How this collection is scoped

Read the module docstring in
`tools/collections/build_copernicus-ems-conflict.py` first: it gives the
exact, reproducible activations-API filter that found the 15 (then 14,
then 3) EMSR codes this collection draws from, and why `DELINEATION` and
`REFERENCE` products, `OVERVIEW`-scale GRADING products, and 11 of the 15
candidate activations are out of scope.

Rebuild by re-running the activations-API query in that docstring against
`https://mapping.emergency.copernicus.eu/activations/api/activations/` (filter `category.name == 'Humanitarian Crisis'`,
`code` starting `EMSR`, plus `EMSR103` by name/reason text), then checking
each candidate's own activation page
(`https://mapping.emergency.copernicus.eu/activations/<code>/`) for a GRADING-type product
link. This builder hardcodes the resulting 20-file `PRODUCTS` list rather
than re-scraping it on every run, because all 3 source activations are
`closed: true` on the producer's own API (confirmed 2026-12-11): the file
list cannot grow.

## Keys

- No single-column producer key. `event_id` is this builder's own derived
  row-ordinal id (`<activation_code>_<AOI>_<product_code>_<sequence>`),
  not a Copernicus EMS field.
- `activation_code` joins to the producer's own activation page.

## CRS and geometry

Geometry is CRS84 (longitude, latitude): MultiPolygon for EMSR071, EMSR103
and EMSR341's El Beid AOI, Point for EMSR341's Rann AOI. Reprojected at
build time from each shapefile's own CRS (EMSR071 EPSG:32634, EMSR103
EPSG:32636, EMSR341 already EPSG:4326) with geopandas `to_crs`, then
labelled `OGC:CRS84` (an axis-order label, not a second reprojection).
GeoParquet 2.0, Hilbert-sorted, with a bbox covering column.

## Quirks that change a query

- `damage_class` is NULL, not `"no_damage"`, for a structure the producer
  marked not individually assessed. Filter `damage_class IS NOT NULL` to
  get only assessed structures.
- Mixed geometry: a query that assumes every row is a polygon (for example
  `ST_Area`) fails or returns 0 on EMSR341's Rann rows. Filter
  `ST_GeometryType(geometry) IN ('POLYGON', 'MULTIPOLYGON')` first if the
  query needs an area.
- tylertoo writes a DATE column into tiles as a STRING: a style that
  matches `event_date` compares it to a JSON string, not a date literal.

## Recipes

Reproduce every number in the README:

```sql
INSTALL spatial; LOAD spatial;
SELECT count(*) AS rows,
       sum(CASE WHEN geometry IS NULL THEN 1 ELSE 0 END) AS no_geom,
       count(DISTINCT activation_code) AS activations,
       min(event_date) AS min_date, max(event_date) AS max_date
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/copernicus-ems-conflict/copernicus-ems-conflict.parquet');
```

Rows by activation and area of interest:

```sql
SELECT activation_code, activation_name, aoi_name, count(*) AS rows
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/copernicus-ems-conflict/copernicus-ems-conflict.parquet') GROUP BY ALL ORDER BY activation_code, aoi_name;
```

Join to UCDP's events near Bangui (CAF) to see recorded violence near a
graded structure. A degree-box prefilter keeps this cheap (AGENTS.md
"duckdb-spatial limits"):

```sql
INSTALL spatial; LOAD spatial;
SELECT u.event_id, u.event_date, count(*) AS nearby_graded_structures
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.parquet') u
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/copernicus-ems-conflict/copernicus-ems-conflict.parquet') d
  ON u.iso3 = 'CAF'
  AND d.activation_code = 'EMSR071'
  AND ST_XMin(d.geometry) BETWEEN ST_X(u.geometry) - 0.05 AND ST_X(u.geometry) + 0.05
  AND ST_YMin(d.geometry) BETWEEN ST_Y(u.geometry) - 0.05 AND ST_Y(u.geometry) + 0.05
GROUP BY ALL
ORDER BY nearby_graded_structures DESC
LIMIT 10;
```

Label lon/lat geometry `'OGC:CRS84'` in `ST_Transform`, never `'EPSG:4326'`,
which swaps the axes.

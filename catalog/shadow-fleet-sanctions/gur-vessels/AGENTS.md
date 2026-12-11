# gur-vessels

## Keys

- `imo` is the vessel's IMO number and the primary key. It joins to
  `gur-port-visits.imo`, and to the IMO numbers inside `gur-ports.vessel_imos`
  and `gur-companies.vessel_imos` (both stored as a JSON array of strings).
- `gur_id` is GUR's own internal id, taken from the vessel detail page URL.
  It joins to `gur-port-visits.vessel_gur_id` and `gur-masters.vessel_gur_id`.

## CRS and geometry

Geometry is a MultiPoint in CRS84 (longitude, latitude), one point per
geocoded port in `visited_ports`. GUR publishes no coordinate for a vessel
itself. This catalog builds the MultiPoint from the port positions also
published in `gur-port-visits` and `gur-ports`. A vessel with no geocoded
visited port keeps a null geometry. The file is GeoParquet 2.0,
Hilbert-sorted, with a bbox covering column.

## Quirks that change a query

- There is no vessel-level date column. `updated_date` and `scrape_date`
  are both plain text, not a parsed date. Re-check their format against
  the site before casting either one to DATE.
- A vessel's geometry is an aggregate of its visited ports, not a single
  reported location. `ST_Centroid(geometry)` is this catalog's summary of
  where the vessel has called, not a position GUR published.
- `sanctioned_eu`, `sanctioned_us`, `sanctioned_uk`, `sanctioned_ua`,
  `sanctioned_ch` and `sanctioned_ca` come from a case-insensitive text
  match against `sanctioned_by`, not a per-authority field GUR publishes.
- Filter `geometry IS NOT NULL` before any spatial predicate.

## Recipes

Every query below was run against the published file at build time.

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
```

Reproduce every number in the README:

```sql
SELECT count(*) AS vessels,
       count(geometry) AS with_position,
       sum(CASE WHEN shadow_fleet THEN 1 ELSE 0 END) AS shadow_fleet,
       sum(CASE WHEN sanctioned_eu OR sanctioned_us OR sanctioned_uk
                 OR sanctioned_ua OR sanctioned_ch OR sanctioned_ca
            THEN 1 ELSE 0 END) AS sanctioned_any,
       sum(CASE WHEN ais_shutdown THEN 1 ELSE 0 END) AS ais_shutdown,
       sum(CASE WHEN calling_at_russian_ports THEN 1 ELSE 0 END) AS calling_russian,
       min(build_year) AS min_build_year,
       max(build_year) AS max_build_year
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/gur-vessels.parquet');
```

Join this collection to another collection in this catalog. Count each
vessel's recorded port visits:

```sql
SELECT v.imo, v.name, count(DISTINCT p.port_id) AS visits_recorded
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/gur-vessels.parquet') v
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-port-visits/gur-port-visits.parquet') p ON p.imo = v.imo
GROUP BY v.imo, v.name
ORDER BY visits_recorded DESC
LIMIT 10;
```

Vessels sanctioned by the most of the six authorities this catalog flags:

```sql
SELECT name, imo,
       sanctioned_eu::INT + sanctioned_us::INT + sanctioned_uk::INT +
       sanctioned_ua::INT + sanctioned_ch::INT + sanctioned_ca::INT AS authorities
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/gur-vessels.parquet')
ORDER BY authorities DESC, name
LIMIT 20;
```

Use a degree box with `ST_Distance_Sphere` for a real distance.
`ST_Distance_Spheroid` returns NaN in duckdb-spatial, and
`ST_DWithin_Spheroid` is unusable. Label lon/lat geometry `'OGC:CRS84'` in
`ST_Transform`, never `'EPSG:4326'`, which swaps the axes.

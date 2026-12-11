# gur-port-visits

## Keys

- A row has no single-column primary key. The pair (`imo`, `port_id`)
  identifies one vessel-port association.
- `imo` and `vessel_gur_id` both join to `gur-vessels` (`imo` and `gur_id`
  respectively). This builder uses `vessel_gur_id` internally to copy the
  four `vessel_*` columns onto each row.
- `port_id` joins to `gur-ports.port_id`.

## CRS and geometry

Geometry is a single Point per row in CRS84 (longitude, latitude), copied
from the port's own position. The file is GeoParquet 2.0, Hilbert-sorted,
with a bbox covering column. A row whose port has no coordinate keeps a
null geometry.

## Quirks that change a query

- There is no date column anywhere in this collection or in `gur-ports`.
  GUR publishes no date of call. Do not write a query that filters a
  vessel-port pair by time.
- `vessel_type`, `vessel_ais_shutdown`, `vessel_sanctioned_by` and
  `vessel_build_year` are a snapshot copied from `gur-vessels` at the time
  this collection was last built, not a value from the vessel-port
  association itself. Join to `gur-vessels` directly for any other field,
  or for the current value of one of these four.
- This collection must be built after `gur-vessels`. The builder raises a
  clear error if the `gur-vessels` Parquet is missing.
- `vessel_sanctioned_by` is a JSON array of strings, stored as text. Count
  its elements with `from_json`, shown below, not with `len()`, which
  returns the character count of the text. Parse the array as JSON. A
  regular expression that counts quoted runs gives a wrong count when a
  name holds an escaped quote.
- Filter `geometry IS NOT NULL` before any spatial predicate.

## Recipes

Every query below was run against the published file at build time.

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
```

Reproduce every number in the README:

```sql
SELECT count(*) AS pairs,
       count(geometry) AS with_position,
       sum(CASE WHEN is_russian THEN 1 ELSE 0 END) AS russian_pairs,
       count(DISTINCT imo) AS vessels,
       count(DISTINCT port_id) AS ports,
       sum(CASE WHEN vessel_ais_shutdown THEN 1 ELSE 0 END) AS ais_shutdown,
       min(vessel_build_year) AS min_build_year,
       max(vessel_build_year) AS max_build_year
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-port-visits/gur-port-visits.parquet');
```

Join this collection to another collection in this catalog. Pull a vessel
field that this builder did not copy onto the row:

```sql
SELECT vi.port_name, vi.port_country, ve.name, ve.mmsi, ve.gross_tonnage
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-port-visits/gur-port-visits.parquet') vi
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/gur-vessels.parquet') ve ON ve.gur_id = vi.vessel_gur_id
LIMIT 10;
```

Use the copied `vessel_sanctioned_by` column for the sanctioning-bodies
reading the style plan asks for, with no join at all:

```sql
SELECT port_name, vessel_name,
       len(from_json(vessel_sanctioned_by, '["VARCHAR"]')) AS sanctioning_bodies
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-port-visits/gur-port-visits.parquet')
WHERE vessel_sanctioned_by IS NOT NULL
ORDER BY sanctioning_bodies DESC
LIMIT 10;
```

Check this collection's port-level counts against `gur-ports`:

```sql
SELECT p.name, p.country, p.vessel_count AS stored,
       count(DISTINCT v.imo) AS from_visits
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/gur-ports.parquet') p
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-port-visits/gur-port-visits.parquet') v USING (port_id)
GROUP BY p.name, p.country, p.vessel_count
ORDER BY from_visits DESC
LIMIT 10;
```

Use a degree box with `ST_Distance_Sphere` for a real distance.
`ST_Distance_Spheroid` returns NaN in duckdb-spatial, and
`ST_DWithin_Spheroid` is unusable. Label lon/lat geometry `'OGC:CRS84'` in
`ST_Transform`, never `'EPSG:4326'`, which swaps the axes.

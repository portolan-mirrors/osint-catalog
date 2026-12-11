# gur-ports

## Keys

- `port_id` is the primary key. It is GUR's own port identifier, taken from
  the map data on a vessel detail page.
- `port_id` joins to `gur-port-visits.port_id`.
- `vessel_imos` holds the IMO numbers as JSON text. Unnest it to join to
  `gur-vessels.imo`.

## CRS and geometry

Geometry is a single Point per port in CRS84 (longitude, latitude). The file
is GeoParquet 2.0, Hilbert-sorted, with a bbox covering column. A port with
no coordinate keeps a NULL geometry.

## Quirks that change a query

- There is no date column anywhere in this collection or in
  `gur-port-visits`. GUR publishes no date of call. Do not write a query
  that filters a port visit by time.
- `vessel_count` counts distinct vessel IMO numbers, not calls.
- Filter `geometry IS NOT NULL` before any spatial predicate.

## Recipes

Every query below was run against the published file at build time.

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
```

Reproduce every number in the README:

```sql
SELECT count(*) AS ports,
       count(geometry) AS with_position,
       sum(CASE WHEN is_russian THEN 1 ELSE 0 END) AS russian_ports,
       count(DISTINCT country) AS countries,
       min(vessel_count) AS min_vessels,
       max(vessel_count) AS max_vessels,
       round(avg(vessel_count), 1) AS mean_vessels
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/gur-ports.parquet');
```

Join this collection to another collection in this catalog. Count the
vessel-port pairs per port and check them against the stored count:

```sql
SELECT p.name, p.country, p.vessel_count AS stored,
       count(DISTINCT v.imo) AS from_visits
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/gur-ports.parquet') p
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-port-visits/gur-port-visits.parquet') v USING (port_id)
GROUP BY p.name, p.country, p.vessel_count
ORDER BY from_visits DESC
LIMIT 10;
```

Ports outside Russia that GUR connects to the most listed vessels:

```sql
SELECT name, country, vessel_count
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/gur-ports.parquet')
WHERE NOT is_russian
ORDER BY vessel_count DESC, name
LIMIT 20;
```

The catalog's founding question needs a conflict-event collection on the
other side of the join. None is built yet. When one is, the join runs on
geometry with `ST_DWithin`, and this file gains a tested recipe for it. The
pattern is in the root AGENTS.md.

Use a degree box with `ST_Distance_Sphere` for a real distance.
`ST_Distance_Spheroid` returns NaN in duckdb-spatial, and
`ST_DWithin_Spheroid` is unusable. Label lon/lat geometry `'OGC:CRS84'` in
`ST_Transform`, never `'EPSG:4326'`, which swaps the axes.

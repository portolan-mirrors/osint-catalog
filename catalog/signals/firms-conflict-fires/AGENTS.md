# firms-conflict-fires

## Keys

No single-column primary key. A row is one VIIRS detection; `(geometry,
acq_datetime, sensor)` is unique in practice but not enforced. `zone` is the
join key to a damage-assessment or conflict-event collection scoped to the
same area.

## CRS and geometry

Point geometry, CRS84 (longitude, latitude). GeoParquet 2.0, Hilbert-sorted,
with a bbox covering column. Every row has a geometry; FIRMS publishes no row
without a detection coordinate.

## The 4 zones

| Zone | Start date | Bbox (xmin, ymin, xmax, ymax) |
|---|---|---|
| gaza-israel-lebanon | 2023-10-07 | (34.2188, 29.4906, 36.6237, 34.6921) |
| ukraine | 2022-02-24 | (22.1371, 44.3846, 40.2278, 52.3797) |
| sudan | 2023-04-15 | (21.8146, 8.6825, 38.8468, 22.2249) |
| syria | 2013-06-04 | (35.6136, 32.3111, 42.3763, 37.3206) |

Bboxes were checked 2026-12-11 against the Fieldmaps subnational catalog
(`ref-fieldmaps-admin`, `tools/sources.d/reference.json`). For each zone's
country or countries, the check was:

```sql
INSTALL spatial; LOAD spatial;
SELECT min(ST_XMin(geometry)), min(ST_YMin(geometry)),
       max(ST_XMax(geometry)), max(ST_YMax(geometry))
FROM read_parquet('https://data.source.coop/fieldmaps/subnational/iso3/ukr/adm1_polygons.parquet');
```

run once per iso3 (`ukr`, `pse`, `isr`, `lbn`, `sdn`, `syr`), unioning the 3
for the Gaza/Israel/Lebanon zone. There is no `iso3/<cc>/adm0_polygons.parquet`
in this catalog (it 404s), so the admin-1 union stands in for the country
extent.

## Quirks that change a query

- `sensor LIKE 'VIIRS%'` is already applied: every row is VIIRS. `instrument`
  is kept from the upstream schema but is always `'VIIRS'` here.
- `type = 0 OR type IS NULL` is already applied: a near-real-time row (no
  `type`) is kept, a volcano/static-source/offshore row (`type` 1, 2 or 3) is
  not.
- `zone` is assigned in priority order (gaza-israel-lebanon, ukraine, sudan,
  syria) for the rare row inside more than one zone's bbox. Do not assume the
  4 zones are disjoint on disk; they are disjoint by this column.
- This file carries only the 4 zones above. For any other area, read the
  upstream FIRMS Portolan catalog directly:
  [https://data.source.coop/portolan-mirrors/firms-catalog/detections/collection.json](https://data.source.coop/portolan-mirrors/firms-catalog/detections/collection.json).

## Recipes

Every query below was run against the published file at build time, except
the gur-ports join (see the note after it).

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
SET geometry_always_xy = true;
```

Reproduce the per-zone counts in the README:

```sql
SELECT zone, count(*) AS detections, min(acq_date) AS from_date,
       max(acq_date) AS to_date, round(avg(frp), 1) AS mean_frp_mw
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/signals/firms-conflict-fires/firms-conflict-fires.parquet')
GROUP BY zone
ORDER BY detections DESC;
```

Fire activity by month, for the ukraine zone:

```sql
SELECT date_trunc('month', acq_date) AS month, count(*) AS detections,
       round(sum(frp), 0) AS total_frp_mw
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/signals/firms-conflict-fires/firms-conflict-fires.parquet')
WHERE zone = 'ukraine'
GROUP BY month
ORDER BY month;
```

Join to another collection in this catalog. `gur-ports` (shadow-fleet-sanctions)
carries Russian-connected ports with a position; this finds fire detections in
the ukraine zone within about 25 km of a Russian-connected port, using a
degree-box prefilter plus `ST_Distance_Sphere` (duckdb-spatial's
`ST_DWithin_Spheroid` is unusable and `ST_Distance_Spheroid` returns NaN; see
the root AGENTS.md). A run on 2026-12-11 returned fire detections beside
Port Zheleznyy Rog and TamanNefteGaz on the Taman peninsula, which are real
oil terminals. A fire near a port is not evidence of an attack on it. Read it
as a place to look, and confirm it against another source.

```sql
INSTALL spatial; LOAD spatial;
SET geometry_always_xy = true;
SELECT f.acq_date, f.frp, p.name AS port, p.country
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/signals/firms-conflict-fires/firms-conflict-fires.parquet') f
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/gur-ports.parquet') p
  ON p.geometry IS NOT NULL
  AND f.zone = 'ukraine' AND p.is_russian
  AND ST_X(f.geometry) BETWEEN ST_X(p.geometry) - 0.3 AND ST_X(p.geometry) + 0.3
  AND ST_Y(f.geometry) BETWEEN ST_Y(p.geometry) - 0.3 AND ST_Y(p.geometry) + 0.3
  AND ST_Distance_Sphere(f.geometry, p.geometry) <= 25000
ORDER BY f.acq_date DESC
LIMIT 50;
```

Label lon/lat geometry `'OGC:CRS84'` in any `ST_Transform`, never
`'EPSG:4326'`, which swaps the axes.

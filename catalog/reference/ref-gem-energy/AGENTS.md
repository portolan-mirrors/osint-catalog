# ref-gem-energy

## What this collection carries

Nothing. `mc.has_data("ref-gem-energy")` is `False`: this collection's `mode` is
`reference`. The `upstream-data` asset names Global Energy Monitor's own
LNG terminals file; this catalog hosts no copy of it.

## The upstream collection

[Global Energy Monitor: LNG terminals](https://data.source.coop/portolan-mirrors/global-energy-monitor-catalog/oil-and-gas/lng-terminals/collection.json) (CC BY 4.0),
1,273 terminal units worldwide. Point geometry, CRS84.

## Recipe

Tested against the live upstream file and this catalog's own published
`gur-ports`. The degree-box prefilter on both sides of the join runs before
`ST_Distance_Sphere`, per the catalog's performance rule.

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SET geometry_always_xy = true;

WITH ports AS (
    SELECT port_id, name, country, geometry
    FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/gur-ports.parquet')
    WHERE geometry IS NOT NULL AND is_russian
), terms AS (
    SELECT unitname, country_area, status, geometry
    FROM read_parquet('https://data.source.coop/portolan-mirrors/global-energy-monitor-catalog/oil-and-gas/lng-terminals/lng-terminals.parquet')
    WHERE geometry IS NOT NULL
      AND ST_X(geometry) BETWEEN 25 AND 50
      AND ST_Y(geometry) BETWEEN 40 AND 70
)
SELECT p.name AS port, p.country, t.unitname AS lng_terminal, t.status,
       round(ST_Distance_Sphere(p.geometry, t.geometry) / 1000.0, 1) AS km
FROM ports p, terms t
WHERE ST_X(p.geometry) BETWEEN ST_X(t.geometry) - 1 AND ST_X(t.geometry) + 1
  AND ST_Y(p.geometry) BETWEEN ST_Y(t.geometry) - 1 AND ST_Y(t.geometry) + 1
  AND ST_Distance_Sphere(p.geometry, t.geometry) < 150000
ORDER BY km LIMIT 20;
```

## Quirks that change a query

- `ST_Distance_Spheroid` returns NaN in duckdb-spatial; this recipe uses
  `ST_Distance_Sphere`, which does not.
- Both prefilters (the `+/-1` degree box and the final `< 150000`
  metre cutoff) run before the sort; do not drop the degree box even though
  it looks redundant with the metre cutoff, it is what keeps the cross join
  cheap (`shadow-fleet-sanctions/gur-ports` has 1,273 candidate
  terminals, most of them nowhere near Russia).
- `gur-ports.is_russian` is GUR's own flag; it is not the same thing as
  this terminal file's own `country_area` column, which is Global Energy
  Monitor's.

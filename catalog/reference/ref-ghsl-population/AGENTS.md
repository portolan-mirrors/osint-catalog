# ref-ghsl-population

## What this collection carries

Nothing. `mc.has_data("ref-ghsl-population")` is `False`: this collection's `mode` is
`reference`. The `upstream-data` asset names GHSL's own STAC-GeoParquet tile
index, items.parquet; this catalog hosts no copy of any tile.

## The upstream collection

[GHSL population 2025](https://data.source.coop/nlebovits/ghsl/pop-2025/collection.json) (CC BY 4.0), 100 m resolution,
ESRI:54009 (Mollweide) projection, 332 tiles with a nodata value
of -200. `items.parquet` is a STAC-GeoParquet index: one row per tile, with
a `bbox` struct column (cheap to filter on) and an `assets.data` struct
holding the tile's own COG href and band statistics.

## Why there is no raster-sampling recipe

`SELECT function_name FROM duckdb_functions() WHERE function_name ILIKE
'%raster%' OR function_name ILIKE '%value%'` returns no pixel-value
function in this environment's duckdb-spatial build (checked 2026-12-11).
The recipe below resolves the tile; sampling a specific point's population
needs `gdallocationinfo` or `rasterio.sample` against the resolved COG href,
outside DuckDB. Do not assume a future duckdb-spatial version added raster
support without checking `duckdb_functions()` again first.

## Recipe

Tested against the live upstream tile index and this catalog's own
published `unosat-gaza-damage`.

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

WITH aoi AS (
    SELECT min(ST_XMin(geometry)) AS xmin, min(ST_YMin(geometry)) AS ymin,
           max(ST_XMax(geometry)) AS xmax, max(ST_YMax(geometry)) AS ymax
    FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-gaza-damage/unosat-gaza-damage.parquet') WHERE geometry IS NOT NULL
)
SELECT id, assets.data.href AS cog_href, assets.data.bands[1].name AS band,
       assets.data.bands[1].statistics.maximum AS max_population_per_pixel
FROM read_parquet('https://data.source.coop/nlebovits/ghsl/pop-2025/items.parquet'), aoi
WHERE bbox.xmin <= aoi.xmax AND bbox.xmax >= aoi.xmin
  AND bbox.ymin <= aoi.ymax AND bbox.ymax >= aoi.ymin;
```

Then, outside DuckDB, sample the resolved `cog_href` at a point:

```text
gdallocationinfo -valonly -wgs84 <cog_href> <longitude> <latitude>
```

## Quirks that change a query

- The `bbox` struct on `items.parquet` is a cheap scalar comparison; it is
  the only reason this lookup runs in under a second instead of scanning
  332 tile footprints as full geometry. Keep filtering on `bbox.*`, not on
  `ST_Intersects(geometry, ...)`, for this file.
- Nodata is -200, not 0 or NaN. A sampled pixel equal to -200 means no data,
  not zero population.
- The grid is in ESRI:54009 (Mollweide), not CRS84. `gdallocationinfo
  -wgs84` reprojects the query point for you; do not pass raw longitude and
  latitude to a tool that expects Mollweide metres.

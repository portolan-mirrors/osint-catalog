#!/usr/bin/env python3
"""reference/ref-ghsl-population: GHSL population 2025 (100 m, Mollweide).

No data here (AGENTS.md "Three collection modes", mode `reference`). This
collection points at the GHSL population 2025 epoch, already published as a
Portolan catalog (https://data.source.coop/nlebovits/ghsl/catalog.json), and
gives a tested DuckDB recipe that resolves the one 100 m COG tile covering an
area of interest in this catalog (here, the Gaza damage-assessment slice's
own bbox).

The population grid is one Cloud-Optimized GeoTIFF per tile (332 tiles for
this epoch), not a table of rows: `duckdb_functions()` in this environment's
duckdb-spatial build has no raster pixel-value function (checked
2026-12-11), so a pixel cannot be sampled in pure SQL here. The recipe below
does the part DuckDB can do, a spatial lookup against the tile index, and
documents the external (GDAL/rasterio) step that reads the resolved tile.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import duckdb  # noqa: E402

import osintcommon as mc  # noqa: E402
import ref_common as rc  # noqa: E402

CID = "ref-ghsl-population"
UPSTREAM_COLLECTION = "https://data.source.coop/nlebovits/ghsl/pop-2025/collection.json"
UPSTREAM_DATA = "https://data.source.coop/nlebovits/ghsl/pop-2025/items.parquet"


def run_recipe() -> dict:
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;")
    gaza = mc.publish_dir("unosat-gaza-damage") / "unosat-gaza-damage.parquet"
    bbox = con.execute(f"""
        SELECT min(ST_XMin(geometry)), min(ST_YMin(geometry)),
               max(ST_XMax(geometry)), max(ST_YMax(geometry))
        FROM read_parquet('{gaza}') WHERE geometry IS NOT NULL
    """).fetchone()
    t0 = time.monotonic()
    tile = con.execute(f"""
        SELECT id, assets.data.href, assets.data.bands[1].name,
               assets.data.bands[1].unit, assets.data.bands[1].nodata,
               assets.data.bands[1].statistics.maximum
        FROM read_parquet('{UPSTREAM_DATA}')
        WHERE bbox.xmin <= {bbox[2]} AND bbox.xmax >= {bbox[0]}
          AND bbox.ymin <= {bbox[3]} AND bbox.ymax >= {bbox[1]}
    """).fetchall()
    elapsed = time.monotonic() - t0
    n_tiles = con.execute(f"SELECT count(*) FROM read_parquet('{UPSTREAM_DATA}')").fetchone()[0]
    con.close()
    return {"bbox": list(bbox), "tiles": tile, "elapsed": elapsed, "n_tiles": n_tiles}


def main() -> int:
    p = run_recipe()
    mc.log(CID, f"recipe ran in {p['elapsed']:.1f}s, {len(p['tiles'])} tile(s) matched "
                f"out of {p['n_tiles']} total")

    tile_rows = "\n".join(
        f"| `{tid}` | `{href}` | {name} | {maxv:,.0f} max |"
        for tid, href, name, unit, nodata, maxv in p["tiles"])

    mc.write_collection(
        collection_id=CID,
        title="Reference: GHSL population 2025 (100 m, Mollweide)",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"No data is mirrored here. This collection points at the GHSL "
            f"population 2025 epoch (100 m, Mollweide), already published as "
            f"a Portolan catalog at [{UPSTREAM_COLLECTION}]({UPSTREAM_COLLECTION}), "
            f"and documents a tested DuckDB recipe that resolves the one 100 m "
            f"Cloud-Optimized GeoTIFF tile (of {p['n_tiles']} that make up this "
            f"epoch) covering an area of interest in this catalog, here the "
            f"Gaza damage-assessment slice's own bounding box. The lookup ran "
            f"in {p['elapsed']:.2f} seconds against the live tile index."
        ),
        keywords=["reference", "population", "GHSL", "raster", "Mollweide",
                  mc.license_keyword(CID)],
        bbox=[-179.987, -61.299, 179.987, 89.091],
        temporal=(mc.now_iso(), None),
        row_count=None,
        columns=[],
        data_path=None,
        data_title=None,
        pmtiles_path=None,
        pmtiles_title=None,
        styles=[],
        primary_geometry=None,
        extra_links=[
            rc.related_link(UPSTREAM_COLLECTION,
                            "GHSL population 2025 (upstream Portolan collection)"),
        ],
    )

    body = f"""## What this points at

The [GHSL mirror](https://data.source.coop/nlebovits/ghsl/catalog.json) is a
cloud-native copy of the European Commission Joint Research Centre's
GHS-POP R2023A population grids: twelve five-yearly epochs from 1975 to
2030 at 100 m. This collection carries no data of its own: it names the
2025 epoch, [`pop-2025`]({UPSTREAM_COLLECTION}), the one that is closest in
time to this catalog's own conflict and damage data.

## Why there is no single join query

GHS-POP is a raster, split into {p['n_tiles']} Cloud-Optimized GeoTIFF
tiles for this epoch, each covering one region of the Mollweide (ESRI:54009)
grid. Reading a pixel value out of a GeoTIFF is not something duckdb-spatial
can do in this environment: querying `duckdb_functions()` for anything
matching `raster` or `value` returned no pixel-sampling function (checked
2026-12-11). This collection's DuckDB recipe does the part DuckDB can do,
finding the right tile, and the rest (reading the pixel) needs GDAL or
rasterio outside DuckDB.

## What the recipe found

Looking up which tile(s) of the 100 m population grid cover the bounding
box of this catalog's own `damage-assessments/unosat-gaza-damage` slice
({p['bbox'][0]:.3f}, {p['bbox'][1]:.3f}, {p['bbox'][2]:.3f}, {p['bbox'][3]:.3f}),
in {p['elapsed']:.2f} seconds:

| Tile | COG href | Band | Statistics |
|---|---|---|---|
{tile_rows}

## What this must not be used for

This collection carries no data. GHSL population is a modelled population
grid, not a count of named individuals; it must not be read as identifying
anyone at a specific address.
"""
    rc.write_reference_readme(CID, body)

    gaza_url = f"{mc.coll_url('unosat-gaza-damage')}/unosat-gaza-damage.parquet"
    agents = f"""# ref-ghsl-population

## What this collection carries

Nothing. `mc.has_data("{CID}")` is `False`: this collection's `mode` is
`reference`. The `upstream-data` asset names GHSL's own STAC-GeoParquet tile
index, items.parquet; this catalog hosts no copy of any tile.

## The upstream collection

[GHSL population 2025]({UPSTREAM_COLLECTION}) (CC BY 4.0), 100 m resolution,
ESRI:54009 (Mollweide) projection, {p['n_tiles']} tiles with a nodata value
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
    FROM read_parquet('{gaza_url}') WHERE geometry IS NOT NULL
)
SELECT id, assets.data.href AS cog_href, assets.data.bands[1].name AS band,
       assets.data.bands[1].statistics.maximum AS max_population_per_pixel
FROM read_parquet('{UPSTREAM_DATA}'), aoi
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
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md (reference, no data)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

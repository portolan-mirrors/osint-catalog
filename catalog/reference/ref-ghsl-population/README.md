# Reference: GHSL population 2025 (100 m, Mollweide)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/reference/ref-ghsl-population/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

## What this points at

The [GHSL mirror](https://data.source.coop/nlebovits/ghsl/catalog.json) is a
cloud-native copy of the European Commission Joint Research Centre's
GHS-POP R2023A population grids: twelve five-yearly epochs from 1975 to
2030 at 100 m. This collection carries no data of its own: it names the
2025 epoch, [`pop-2025`](https://data.source.coop/nlebovits/ghsl/pop-2025/collection.json), the one that is closest in
time to this catalog's own conflict and damage data.

## Why there is no single join query

GHS-POP is a raster, split into 332 Cloud-Optimized GeoTIFF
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
(34.220, 31.227, 34.565, 31.592),
in 3.99 seconds:

| Tile | COG href | Band | Statistics |
|---|---|---|---|
| `pop-2025-R6_C22` | `./GHS_POP_E2025_GLOBE_R2023A_54009_100_V1_0_R6_C22.tif` | population | 6,483 max |

## What this must not be used for

This collection carries no data. GHSL population is a modelled population
grid, not a count of named individuals; it must not be read as identifying
anyone at a specific address.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`items.parquet`](https://data.source.coop/nlebovits/ghsl/pop-2025/items.parquet) | hosted by the upstream catalog |

This collection carries no data of its own (AGENTS.md "Three collection
modes": mode `reference`). The asset above is the upstream's own file, named
here so the collection satisfies rashid PTL-AST-007 honestly rather than by
inventing a local copy. The [agent guide](AGENTS.md) has the tested query
that joins it to this catalog's own collections.

## Source and license

Producer: [European Commission, Joint Research Centre](https://ghsl.jrc.ec.europa.eu/).
Original source: [GHSL population 2025 (100 m, Mollweide)](https://data.source.coop/nlebovits/ghsl/pop-2025/collection.json).

Mirrored release: **see collection.json `updated`**.

License: [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). 

Attribution: *European Commission, Joint Research Centre, GHS-POP R2023A*

Cite as: *GHSL population 2025 (100 m, Mollweide).*

This catalog hosts no copy of this data. This collection points at the
upstream and gives a tested query that joins it to this catalog's own
collections; it is not a mirror, a slice or a conversion, so there is no
"changes from the source" to report.
The producer does not endorse this catalog.

# Reference: NASA FIRMS all-time fire detection count (A5 grid)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/reference/ref-firms/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [CC0 1.0 Universal (Public Domain Dedication)](https://creativecommons.org/publicdomain/zero/1.0/).

## What this points at

The [NASA FIRMS mirror](https://data.source.coop/portolan-mirrors/firms-catalog/catalog.json)
is a cloud-native copy of NASA's active fire detections (VIIRS and MODIS).
This collection carries no data of its own: it names
[`detections`](https://data.source.coop/portolan-mirrors/firms-catalog/detections/collection.json), and specifically its pre-aggregated
`alltime-r8.parquet` asset: all-time fire counts summed onto NASA's A5
global grid (not H3; the upstream's own AGENTS.md names the A5 grid) at
resolution 8.

## Why the aggregate, not the raw detections

The raw `detections` table is partitioned by year only, one file per year,
millions of rows worldwide, with no bbox-covering column. Filtering a
single year's file to the Gaza bounding box, with or without an added
`acq_date` range filter, took 75 to 141 seconds in repeated tests, all over
the catalog's roughly 30-second budget. The `alltime-r8.parquet` aggregate
(42 MB, one row per A5 cell, each row carrying its own `bbox` struct that
DuckDB can push a predicate into) answers "how many fires has this area
ever had" in about 18.5 seconds. It cannot answer "how many
fires in this one week", because it sums across all time; reach for the
year-partitioned raw table for that, and budget well over a minute for a
bbox-filtered read of it.

## What the recipe found

All-time fire detections in the A5 cells overlapping this catalog's own
`damage-assessments/unosat-gaza-damage` points from 2023-11-26, in
18.5 seconds:

| Cell (SW corner) | All-time detections | Sum FRP | Damage points in cell |
|---|---|---|---|
| (34.17, 31.39) | 217 | 1,232.0 | 1 |
| (34.37, 31.51) | 1,950 | 18,811.1 | 1 |
| (34.30, 31.18) | 538 | 6,384.2 | 1 |
| (34.10, 31.05) | 738 | 7,987.2 | 1 |
| (34.04, 31.26) | 197 | 1,333.8 | 1 |
| (34.42, 31.33) | 782 | 8,505.3 | 0 |

## What this must not be used for

This collection carries no data of its own. An all-time fire count in a
cell over Gaza very likely reflects controlled agricultural burning and
other ordinary activity from years before any conflict, not strikes; do
not read a high count as evidence of anything in particular without the
underlying per-detection dates.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`alltime-r8.parquet`](https://data.source.coop/portolan-mirrors/firms-catalog/detections/alltime-r8.parquet) | upstream |

Pixel grid, CRS and per-band data type, nodata and statistics: `proj:` and
`raster:bands` on the data asset in [collection.json](collection.json). The
[agent guide](AGENTS.md) has the sampling recipes and the quirks.

## Source and license

Producer: [NASA FIRMS](https://firms.modaps.eosdis.nasa.gov/).
Original source: [NASA FIRMS active fire detections: all-time A5 grid aggregate (resolution 8)](https://data.source.coop/portolan-mirrors/firms-catalog/detections/collection.json).

Mirrored release: **see collection.json `updated`**.

License: [CC0 1.0 Universal (Public Domain Dedication)](https://creativecommons.org/publicdomain/zero/1.0/). 

Attribution: *NASA FIRMS, part of NASA's Land, Atmosphere Near real-time Capability for EOS (LANCE)*

Cite as: *NASA FIRMS active fire detections: all-time A5 grid aggregate (resolution 8).*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

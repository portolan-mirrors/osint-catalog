# Reference: FieldMaps Ukraine (UKR) admin boundaries (ADM1)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/reference/ref-fieldmaps-admin/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [Open Data Commons Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Share-alike: attribution is required, and a database derived from this one must be released under the same terms.

## What this points at

FieldMaps publishes edge-matched subnational administrative boundaries for
every country, built from OCHA's Common Operational Datasets (COD-AB), as a
Portolan catalog at
[data.source.coop/fieldmaps/subnational](https://data.source.coop/fieldmaps/subnational/iso3/ukr/collection.json). This
collection carries no data of its own: it names the one collection this
catalog's own recipes actually read, [`iso3/ukr`](https://data.source.coop/fieldmaps/subnational/iso3/ukr/collection.json), and
gives a tested join to `conflict-events/ucdp-ged`.

## Why the per-country file, not the global one

The global `global/adm1-polygons` collection covers every country in one
883 MB GeoParquet file, with no column that lets DuckDB skip rows by
country before decoding geometry. A point-in-polygon join against it,
filtered to Ukraine, took 95 seconds in testing. The per-country file at
`iso3/ukr` (4.4 MB: just Ukraine's own ADM1 through ADM4 polygons, lines and
points) runs the identical join in about 4 seconds, so that is the file
named in this collection's `upstream-data` asset and read by the recipe
below.

## What the recipe found

Joining 27 Ukrainian oblast polygons to every
`conflict-events/ucdp-ged` event inside Ukraine's bounding box, by
`ST_Within`, in 17.5 seconds:

| Oblast | Events | Deaths (`best`) |
|---|---|---|
| Donetska (UKR.005) | 20,774 | 139,386 |
| Kharkivska (UKR.020) | 4,366 | 11,937 |
| Luhanska (UKR.012) | 3,746 | 16,517 |
| Khersonska (UKR.021) | 3,655 | 8,250 |
| Zaporizka (UKR.008) | 3,407 | 7,761 |
| Cherkaska (UKR.023) | 1,549 | 173,271 |
| Sumska (UKR.018) | 846 | 2,266 |
| Dnipropetrovska (UKR.004) | 759 | 1,524 |
| Chernihivska (UKR.025) | 302 | 1,061 |
| Mykolaivska (UKR.014) | 289 | 1,038 |

Every number above comes from running the recipe below at build time, not
from a hand-typed count.

## What this must not be used for

This collection carries no incident data of its own. The join above uses
`conflict-events/ucdp-ged`, whose own README states its use restrictions;
this reference adds only an oblast name, not a new claim about any event.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`adm1_polygons.parquet`](https://data.source.coop/fieldmaps/subnational/iso3/ukr/adm1_polygons.parquet) | upstream |

Pixel grid, CRS and per-band data type, nodata and statistics: `proj:` and
`raster:bands` on the data asset in [collection.json](collection.json). The
[agent guide](AGENTS.md) has the sampling recipes and the quirks.

## Source and license

Producer: [FieldMaps](https://fieldmaps.io).
Original source: [FieldMaps: Ukraine (UKR) edge-matched admin boundaries (ADM1-ADM4)](https://data.source.coop/fieldmaps/subnational/iso3/ukr/collection.json).

Mirrored release: **see collection.json `updated`**.

License: [Open Data Commons Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/). 

Attribution: *FieldMaps, edge-matched subnational boundaries built from OCHA COD-AB sources, fieldmaps.io*

Cite as: *FieldMaps: Ukraine (UKR) edge-matched admin boundaries (ADM1-ADM4).*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

# UNOSAT damage assessment: Sudan

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-sudan-damage/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [CC BY-SA (the upstream collection's `license` field reads 'other', but its `license` link resolves to this)](https://opendefinition.org/licenses/cc-by-sa/). Share-alike: attribution is required, and a database derived from this one must be released under the same terms.

## What this is a slice of

This is a slice of the upstream Portolan [UNOSAT Rapid Mapping
Archive](https://source.coop/portolan-mirrors/unosat)'s
[`ce20230415sdn-other-polygons`](https://data.source.coop/portolan-mirrors/unosat/complex-emergencies/ce20230415sdn/ce20230415sdn-other-polygons/collection.json)
collection, which UNOSAT and the Portolan Mirrors host already publish in
full. This collection never replaces it: it carries the same rows, under
this catalog's damage-assessments group, for a reader who wants Sudan
alongside this catalog's other UNOSAT damage slices.

Unlike the Gaza, Ukraine and Syria slices in this group, this event is not
part of the upstream's `combined/damage-sites` table at all (confirmed
2026-12-11 by a direct DuckDB query that returned zero rows for this event's
code). This slice therefore reads the upstream's own per-event collection,
whole, with no row filter.

## What a row is

One row is one structure or site UNOSAT's imagery analysts assessed from a
satellite image, as a polygon footprint, in El Fasher, North Darfur, from
the El Fasher Damage Assessment Overview HDX dataset.

## Coverage

| Measure | Value |
|---|---|
| Rows | 23,646 |
| With a position | 23,646 |
| Source layers | 1 |
| Assessment image dates | 2023-11-08 to 2024-07-31 |

Rows by source layer and file:

| Source layer | Source file | Rows |
|---|---|---:|
| ElFasher_DA_20240731 | ElFasher_DA_20240731.zip | 23,646 |

Rows by assessment image date:

| Date | Rows |
|---|---:|
| 2023-11-08 | 275 |
| 2023-11-26 | 12 |
| 2024-02-17 | 666 |
| 2024-03-20 | 267 |
| 2024-04-15 | 362 |
| 2024-04-28 | 68 |
| 2024-05-02 | 374 |
| 2024-05-09 | 458 |
| 2024-05-18 | 8,381 |
| 2024-05-20 | 245 |
| 2024-05-23 | 889 |
| 2024-05-26 | 1,137 |
| 2024-05-27 | 421 |
| 2024-05-31 | 1,295 |
| 2024-06-01 | 1,388 |
| 2024-06-06 | 2,495 |
| 2024-06-12 | 1,354 |
| 2024-06-18 | 396 |
| 2024-06-22 | 152 |
| 2024-06-26 | 95 |
| 2024-07-31 | 2,916 |

## No damage classification

**This slice carries no `damage_class` column.** The upstream
`ce20230415sdn-other-polygons` collection's own schema has none (unlike
`combined/damage-sites`, which the Gaza, Ukraine and Syria slices read): it
carries only `latitude`, `longitude`, `date`, `geometry`, `source_layer` and
`source_file`. This collection therefore cannot show which footprints are
more or less severely damaged; it shows only where UNOSAT assessed a
structure or site as changed.

## Quirks

- **Geometry is MultiPolygon, not MultiPoint.** Unlike this group's other
  3 UNOSAT slices, this is a polygon collection: each row is a footprint,
  not a point.
- **No `event_code` column.** The upstream has none; this entire collection
  is one event (CE20230415SDN), so no filter column is needed or carried.
- **No per-row `license` column.** The upstream publishes one license for
  the whole collection (CC BY-SA), not a per-row one.
- **`latitude` and `longitude` duplicate the geometry.** They are carried
  unchanged from the upstream's own columns; this catalog did not verify
  which point of the polygon they represent (likely a centroid or label
  point, but the upstream does not say).

## What this must not be used for

Do not use this collection to target anything or anyone. Every footprint is
a satellite-identified structure or site in an active conflict zone, as
UNOSAT's analysts assessed it from imagery; this catalog has not verified
any position or footprint. Do not geocode anything in this collection more
precisely than UNOSAT already did.

## Licence

License: [CC BY-SA (the upstream collection's `license` field reads 'other', but its `license` link resolves to this)](https://opendefinition.org/licenses/cc-by-sa/). Share-alike: attribution is required, and a database derived from this one must be released under the same terms.

## Where to fix the data

A UNOSAT assessment error belongs with UNOSAT's own data team, through
[data.humdata.org/organization/unosat](https://data.humdata.org/organization/unosat).
A filtering, format or conversion error in this slice, or in the upstream
Portolan mirror it reads, belongs in [an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this
repository, or on the [upstream mirror's own issue tracker]
(https://github.com/portolan-mirrors/unosat/issues).

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`unosat-sudan-damage.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-sudan-damage/unosat-sudan-damage.parquet) | 1.9 MB |
| PMTiles | [`unosat-sudan-damage.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-sudan-damage/unosat-sudan-damage.pmtiles) | 0.4 MB |

Row count: 23,646 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Damage assessment footprints (default) | Every assessed footprint in one colour. The default: this upstream carries no damage classification (unlike the Gaza, Ukraine and Syria slices), so a plain, legible fill is the fairest first view. |
| Assessment image date | Colour by the exact date of the satellite image, oldest lightest to newest darkest. |
| Source layer | Colour by the upstream source layer this polygon came from. |
| Source file | Colour by the HDX file this polygon came from. |

## Source and license

Producer: [United Nations Satellite Centre (UNOSAT)](https://unosat.org/).
Original source: [UNOSAT damage assessments: Sudan](https://data.humdata.org/organization/unosat).

Mirrored release: **see collection.json `updated`**.

License: [CC BY-SA (the upstream collection's `license` field reads 'other', but its `license` link resolves to this)](https://opendefinition.org/licenses/cc-by-sa/). This slice carries no per-row `license` column (unlike the Gaza, Ukraine and Syria slices): the upstream `ce20230415sdn-other-polygons` collection publishes one license for the whole collection, not a per-row one, and every row of it is CC-BY-SA.

Attribution: *UNITAR-UNOSAT, satellite damage assessment for El Fasher, North Darfur, Sudan*

Cite as: *UNOSAT damage assessments: Sudan.*

Changes from the source: this slice reads the upstream's `ce20230415sdn-other-polygons` collection whole (no row filter: the whole upstream collection is this one event) and drops its covering `bbox` struct column in favor of this file's own Hilbert-sort bbox. The upstream's `Date` column is renamed to snake_case `date` (BUILDER_BRIEF.md "snake_case column names"); no other column is renamed. Geometry is carried unchanged from the upstream's own GeoParquet MultiPolygon geometry column. No column in this collection is marked *Derived.*
The producer does not endorse this mirror.

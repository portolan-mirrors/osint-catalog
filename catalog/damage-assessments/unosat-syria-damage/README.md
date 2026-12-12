# UNOSAT damage assessment: Syria

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-syria-damage/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [CC BY-SA (as the source HDX datasets state it, no version)](https://opendefinition.org/licenses/cc-by-sa/). Share-alike: attribution is required, and a database derived from this one must be released under the same terms.

## What this is a slice of

This is a filtered slice of the upstream Portolan [UNOSAT Rapid Mapping
Archive](https://source.coop/portolan-mirrors/unosat)'s
[`combined/damage-sites`](https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/collection.json) collection, which
UNOSAT and the Portolan Mirrors host already publish in full. This
collection never replaces it: it carries only the Syria rows, for a reader
who wants the Syria damage assessment without the other 118 UNOSAT events in
the combined table.

## What a row is

One row is one structure or site UNOSAT's imagery analysts assessed from a
satellite image, in Syria's UNOSAT complex emergency that began 4 June 2013.

## Coverage

| Measure | Value |
|---|---|
| Rows | 315,025 |
| With a position | 315,025 |
| Source layers | 11 |
| Sensor image dates | 2014-04-21 to 2017-11-09 |
| Assessment epochs | 1 to 5 (5 distinct) |

Rows by UNOSAT event code:

| Event code | Event | License | Rows |
|---|---|---|---:|
| `CE20130604SYR` | ce20130604syr | CC-BY-SA | 315,025 |

Rows by license:

| License | Rows |
|---|---:|
| CC-BY-SA | 315,025 |

## Damage classes

**Carried verbatim, not normalized.** UNOSAT's own documentation for the
upstream combined table states plainly that there is no single UNOSAT-wide
damage-class code list, and that class labels are not normalized across
events or exports. This collection does not decode, normalize or invent a
scheme on top of what the upstream already decoded. Every distinct
`damage_class` and `damage_class_code` pair this slice carries, with its row
count:

| damage_class | damage_class_code | Rows |
|---|---|---:|
| Moderate Damage | 3 | 114,568 |
| Severe Damage | 2 | 108,650 |
| Destroyed | 1 | 87,103 |
| No Visible Damage | 6 | 4,041 |
| Impact Crater (Damage to Field) | 7 | 475 |
| Impact Crater (Damage to Road) | 5 | 188 |

## Sensor and confidence

| Sensor | Rows |
|---|---:|
| WorldView-3 | 158,547 |
| Worldview-2 | 76,564 |
| Pleiades | 47,142 |
| Worldview-1 | 24,687 |
| Worldview-3 | 8,085 |

| Confidence | Rows |
|---|---:|
| Medium | 156,950 |
| Very High | 138,826 |
| Uncertain | 19,249 |

## Quirks

- **Geometry is MultiPoint, not Point.** The upstream carries every row as a
  MultiPoint, even where it holds a single location.
- **`license` is per row, not per collection.** This slice is entirely
  CC-BY-SA; the upstream combined table mixes licenses across its 119
  events, and leaves out this event's CC-BY-NC-SA-3.0 damage-sites variant
  (a separate upstream collection,
  `ce20130604syr-damage-sites-cc_by_nc_sa_3_0-epsg_4326`) entirely.
- **`assessment_epoch` is not a date.** It records which epoch of a
  multi-sensor-visit layer a row's class, date, sensor and confidence came
  from (1 = the layer's unnumbered base columns), not a sequence a reader
  can treat as "epoch 1 happened before epoch 2" across different source
  layers.
- **No damage-area polygons.** UNOSAT also publishes two open Syria
  damage-area polygon collections for this event
  (`ce20130604syr-damage-areas-cc_by_4_0` and
  `ce20130604syr-damage-areas-cc_by_sa`). They are not in this slice: this
  entry is a points-only slice, matching its own registry `geometry: point`,
  and each polygon collection is a much larger, raw ArcGIS export, unlike
  the clean, shared schema `combined/damage-sites` gives every event. See
  the registry entry (`tools/sources.d/damage-assessments.json`) for the
  lead. UNOSAT's shelters and shelter-areas layers for this event are out of
  scope for a damage collection and are not in this slice either.

## What this must not be used for

Do not use this collection to target anything or anyone. Every position is
a satellite-identified structure or site in an active conflict zone, as
UNOSAT's analysts assessed it from imagery; this catalog has not verified
any position or damage call. Do not geocode anything in this collection more
precisely than UNOSAT already did.

## Licence

License: [CC BY-SA (as the source HDX datasets state it, no version)](https://opendefinition.org/licenses/cc-by-sa/). Share-alike: attribution is required, and a database derived from this one must be released under the same terms.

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
| GeoParquet | [`unosat-syria-damage.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-syria-damage/unosat-syria-damage.parquet) | 4.0 MB |
| PMTiles | [`unosat-syria-damage.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-syria-damage/unosat-syria-damage.pmtiles) | 2.0 MB |

Row count: 315,025 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Damage class (default) | Colour by `damage_class_label`, darkest for Destroyed and lightest for Possible Damage. The default: severity is the first question a reader asks of a damage assessment. Rows with no label (not assessed) fall back to grey. |
| Sensor image date | Colour by the exact date of the satellite image, oldest lightest to newest darkest. This slice spans the whole 2013-2018 UNOSAT coverage of the event, so dates separate well. |
| Assessment epoch | Colour by `assessment_epoch`. |
| Confidence | Colour by the analyst's confidence in the damage call, darkest for Very High. |
| Sensor | Colour by the satellite sensor that took the image. |

## Source and license

Producer: [United Nations Satellite Centre (UNOSAT)](https://unosat.org/).
Original source: [UNOSAT damage assessments: Syria](https://data.humdata.org/organization/unosat).

Mirrored release: **see collection.json `updated`**.

License: [CC BY-SA (as the source HDX datasets state it, no version)](https://opendefinition.org/licenses/cc-by-sa/). Every row in this slice carries its own `license` column, copied unchanged from the upstream combined table. Every row in this slice is CC-BY-SA. See the collection's own `table:row_count` for the current row count, not this note. The upstream's combined/damage-sites table otherwise mixes CC-BY-SA, CC-BY-4.0 and CC-BY-IGO-3.0 rows catalog-wide (confirmed by direct DuckDB query 2026-12-11) and always leaves out CC-BY-NC-SA rows, so `share-alike` is this catalog's correct class for every row this slice carries.

Attribution: *UNITAR-UNOSAT, satellite damage assessment for Syria*

Cite as: *UNOSAT damage assessments: Syria.*

Changes from the source: this slice applies its own filter (event_code) to the upstream Portolan combined/damage-sites table, read over HTTP, and drops the upstream's own covering `bbox` column in favor of this file's own Hilbert-sort bbox. No column is renamed (the upstream's columns were already snake_case) and no geometry is rebuilt: geometry is carried unchanged from the upstream's own GeoParquet geometry column. No column in this collection is marked *Derived.*: every value is exactly as the upstream Portolan mirror publishes it.
The producer does not endorse this mirror.

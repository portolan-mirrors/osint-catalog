# UNOSAT damage assessment: Ukraine

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-ukraine-damage/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [CC BY-SA (as the source HDX datasets state it, no version)](https://opendefinition.org/licenses/cc-by-sa/). Share-alike: attribution is required, and a database derived from this one must be released under the same terms.

## What this is a slice of

This is a filtered slice of the upstream Portolan [UNOSAT Rapid Mapping
Archive](https://source.coop/portolan-mirrors/unosat)'s
[`combined/damage-sites`](https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/collection.json) collection, which
UNOSAT and the Portolan Mirrors host already publish in full. This
collection never replaces it: it carries only the Ukraine rows, for a
reader who wants the Ukraine damage assessment without the other 118
UNOSAT events in the combined table.

## What a row is

One row is one structure or site UNOSAT's imagery analysts assessed from a
satellite image, in Ukraine's UNOSAT complex emergency that began
24 February 2022.

## Coverage

| Measure | Value |
|---|---|
| Rows | 15,754 |
| With a position | 15,754 |
| Source layers | 11 |
| Sensor image dates | 2022-03-14 to 2022-06-29 |
| Assessment epochs | 1 to 2 (2 distinct) |

Rows by UNOSAT event code:

| Event code | Event | License | Rows |
|---|---|---|---:|
| `CE20220223UKR` | ce20220223ukr | CC-BY-SA | 10,720 |
| `CE20220223UKR` | ce20220223ukr | CC-BY-IGO-3.0 | 5,034 |

Rows by license (the two upstream per-license layers for this event, already
merged into one table upstream):

| License | Rows |
|---|---:|
| CC-BY-SA | 10,720 |
| CC-BY-IGO-3.0 | 5,034 |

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
| Moderate Damage | 3 | 5,513 |
| Severe Damage | 2 | 5,463 |
| Destroyed | 1 | 1,852 |
| Possible Damage | 4 | 907 |
| *(null)* | 3 | 674 |
| *(null)* | 7 | 444 |
| *(null)* | 2 | 406 |
| *(null)* | 1 | 190 |
| *(null)* | 4 | 148 |
| Impact Crater (Damage to Field) | 7 | 71 |
| *(null)* | 5 | 46 |
| Impact Crater (Damage to Road) | 5 | 40 |

## Sensor and confidence

| Sensor | Rows |
|---|---:|
| WorldView-3 | 10,099 |
| Worldview-2 | 3,717 |
| *(null)* | 1,912 |
| Pleiades | 26 |

| Confidence | Rows |
|---|---:|
| Very High | 10,983 |
| Medium | 2,382 |
| *(null)* | 1,922 |
| Uncertain | 467 |

## Quirks

- **Geometry is MultiPoint, not Point.** The upstream carries every row as a
  MultiPoint, even where it holds a single location.
- **`license` is per row, not per collection.** This slice mixes CC-BY-SA
  and CC-BY-IGO-3.0 rows (see above); both are the upstream's own per-row
  license, carried unchanged.
- **`assessment_epoch` is not a date.** It records which epoch of a
  multi-sensor-visit layer a row's class, date, sensor and confidence came
  from (1 = the layer's unnumbered base columns), not a sequence a reader
  can treat as "epoch 1 happened before epoch 2" across different source
  layers.
- **No damage-area polygons.** UNOSAT also publishes two Ukraine
  damage-area polygon collections for this event
  (`ce20220223ukr-damage-areas-cc_by_igo_3_0` and
  `ce20220223ukr-damage-areas-cc_by_sa`, both open enough to include). They
  are not in this slice: each is a much larger, raw ArcGIS export (71 and
  96 columns respectively), unlike the clean, shared schema
  `combined/damage-sites` gives every event. See the registry entry
  (`tools/sources.d/damage-assessments.json`) for the lead.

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
| GeoParquet | [`unosat-ukraine-damage.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-ukraine-damage/unosat-ukraine-damage.parquet) | 0.4 MB |
| PMTiles | [`unosat-ukraine-damage.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-ukraine-damage/unosat-ukraine-damage.pmtiles) | 0.3 MB |

Row count: 15,754 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Damage class (default) | Colour by `damage_class_label`, darkest for Destroyed and lightest for Possible Damage. The default: severity is the first question a reader asks of a damage assessment. Rows with no label (not assessed) fall back to grey. |
| Sensor image date | Colour by the exact date of the satellite image, oldest lightest to newest darkest. This slice spans about 3 months, so it separates less than the Gaza slice does. |
| Assessment epoch | Colour by `assessment_epoch`. This slice carries only 2 epochs, so this style separates little, unlike Gaza's 10 epochs. |
| Confidence | Colour by the analyst's confidence in the damage call, darkest for Very High. |
| Sensor | Colour by the satellite sensor that took the image. 3 sensors appear in this slice. |

## Source and license

Producer: [United Nations Satellite Centre (UNOSAT)](https://unosat.org/).
Original source: [UNOSAT damage assessments: Ukraine](https://data.humdata.org/organization/unosat).

Mirrored release: **see collection.json `updated`**.

License: [CC BY-SA (as the source HDX datasets state it, no version)](https://opendefinition.org/licenses/cc-by-sa/). Every row in this slice carries its own `license` column, copied unchanged from the upstream combined table. This slice mixes CC-BY-SA and CC-BY-IGO-3.0 rows. See the README's 'Rows by license' table for the exact split, not this note. The upstream's combined/damage-sites table otherwise mixes CC-BY-SA, CC-BY-4.0 and CC-BY-IGO-3.0 rows catalog-wide (confirmed by direct DuckDB query 2026-12-11) and always leaves out CC-BY-NC-SA rows, so `share-alike` is this catalog's correct class for every row this slice carries.

Attribution: *UNITAR-UNOSAT, satellite damage assessment for Ukraine*

Cite as: *UNOSAT damage assessments: Ukraine.*

Changes from the source: this slice applies its own filter (event_code) to the upstream Portolan combined/damage-sites table, read over HTTP, and drops the upstream's own covering `bbox` column in favor of this file's own Hilbert-sort bbox. No column is renamed (the upstream's columns were already snake_case) and no geometry is rebuilt: geometry is carried unchanged from the upstream's own GeoParquet geometry column. No PMTiles are generated yet; that is pending the maintainer's style checkpoint (AGENTS.md). No column in this collection is marked *Derived.*: every value is exactly as the upstream Portolan mirror publishes it.
The producer does not endorse this mirror.

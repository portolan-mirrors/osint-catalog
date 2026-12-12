# UNOSAT damage assessment: Gaza Strip

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-gaza-damage/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [CC BY-SA (as the source HDX datasets state it, no version)](https://opendefinition.org/licenses/cc-by-sa/). Share-alike: attribution is required, and a database derived from this one must be released under the same terms.

## What this is a slice of

This is a filtered slice of the upstream Portolan [UNOSAT Rapid Mapping
Archive](https://source.coop/portolan-mirrors/unosat)'s
[`combined/damage-sites`](https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/collection.json) collection, which
UNOSAT and the Portolan Mirrors host already publish in full. This
collection never replaces it: it carries only the Gaza Strip rows, for a
reader who wants the Gaza damage assessment without the other 118 UNOSAT
events in the combined table.

## What a row is

One row is one structure or site UNOSAT's imagery analysts assessed from a
satellite image, in one of the Gaza Strip's two UNOSAT complex emergencies.

## Coverage

| Measure | Value |
|---|---|
| Rows | 804,562 |
| With a position | 804,560 |
| Source layers | 20 |
| Sensor image dates | 2021-05-16 to 2025-09-23 |
| Assessment epochs | 1 to 14 (10 distinct) |

Rows by UNOSAT event code:

| Event code | Event | License | Rows |
|---|---|---|---:|
| `CE20210515PSE` | ce20210515pse | CC-BY-SA | 3,375 |
| `CE20231007PSE` | ce20231007pse | CC-BY-SA | 801,187 |

## Damage classes

**Carried verbatim, not normalized.** UNOSAT's own documentation for the
upstream combined table states plainly that there is no single UNOSAT-wide
damage-class code list, and that class labels are not normalized across
events or exports: the same code can carry differently spelled labels (for
example code `3` appears below as both "Moderate Damage" and "Moderately
damaged"). This collection does not decode, normalize or invent a scheme on
top of what the upstream already decoded. Every distinct `damage_class` and
`damage_class_code` pair this slice carries, with its row count:

| damage_class | damage_class_code | Rows |
|---|---|---:|
| Moderate Damage | 3 | 279,261 |
| Destroyed | 1 | 256,348 |
| Severe Damage | 2 | 105,480 |
| Possible Damage | 4 | 91,926 |
| Moderately damaged | 3 | 22,402 |
| Possible Damage from adjacent impact, debris | 11 | 16,724 |
| Possibly damaged | 4 | 15,012 |
| Severely damaged | 2 | 8,690 |
| No Visible Damage | 6 | 4,100 |
| Impact Crater (Damage to Field) | 7 | 1,288 |
| Impact Crater (Damage to Road) | 5 | 965 |
| *(null)* | *(null)* | 944 |
| Possible damage from adjacent impact, debris | 11 | 870 |
| *(null)* | 7 | 296 |
| *(null)* | 3 | 72 |
| *(null)* | 1 | 67 |
| *(null)* | 4 | 52 |
| *(null)* | 2 | 45 |
| *(null)* | 11 | 15 |
| *(null)* | 5 | 3 |
| No visible damage | 6 | 2 |

Two rows (source layer `Damage_Site_20210528`, event `CE20210515PSE`) carry
an empty geometry and a null `damage_class`; they are kept, not dropped, per
AGENTS.md "Data rules": every source row is kept, with null geometry (or, as
here, an empty one) where the source has none.

## Sensor and confidence

| Sensor | Rows |
|---|---:|
| WorldView-3 | 661,453 |
| Pleiades NEO | 69,146 |
| WorldView-2 | 64,313 |
| WorldView-1 | 5,446 |
| *(null)* | 2,335 |
| Pleiades | 1,865 |
| Sentinel-1 | 4 |

| Confidence | Rows |
|---|---:|
| Very High | 363,345 |
| Medium | 309,598 |
| Uncertain | 130,125 |
| *(null)* | 1,494 |

## Quirks

- **Geometry is MultiPoint, not Point.** The upstream carries every row as a
  MultiPoint, even where it holds a single location. Two rows carry an
  *empty* MultiPoint (zero points) rather than a null geometry; filter on
  `ST_NPoints(geometry) > 0` before mapping, not only `geometry IS NOT NULL`.
- **`license` is per row, not per collection.** This slice is entirely
  CC-BY-SA (see Licence below), but the upstream combined table mixes
  licenses across its 119 events; a query that spans event codes should
  still check `license`.
- **`assessment_epoch` is not a date.** It records which epoch of a
  multi-sensor-visit layer a row's class, date, sensor and confidence came
  from (1 = the layer's unnumbered base columns), not a sequence a reader
  can treat as "epoch 1 happened before epoch 2" across different source
  layers.
- **No damage-area polygons.** UNOSAT also publishes a Gaza damage-area
  polygon layer for `CE20231007PSE`
  (`complex-emergencies/ce20231007pse/ce20231007pse-other-polygons`, also
  CC BY-SA). It is not in this slice: its schema is a much larger, raw
  ArcGIS export, unlike the clean, shared schema `combined/damage-sites`
  gives every event. See the registry entry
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
| GeoParquet | [`unosat-gaza-damage.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-gaza-damage/unosat-gaza-damage.parquet) | 9.5 MB |
| PMTiles | [`unosat-gaza-damage.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-gaza-damage/unosat-gaza-damage.pmtiles) | 4.6 MB |

Row count: 804,562 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Damage class (default) | Colour by `damage_class_label`, darkest for Destroyed and lightest for Possible Damage. The default: severity is the first question a reader asks of a damage assessment. Rows with no label (not assessed) fall back to grey. |
| Sensor image date | Colour by the exact date of the satellite image, oldest lightest to newest darkest. |
| Assessment epoch | Colour by `assessment_epoch`. This is strong here: Gaza carries 10 distinct epochs across its 2 wars. |
| Confidence | Colour by the analyst's confidence in the damage call, darkest for Very High. |
| Sensor | Colour by the satellite sensor that took the image. 6 sensors appear in this slice. |

## Source and license

Producer: [United Nations Satellite Centre (UNOSAT)](https://unosat.org/).
Original source: [UNOSAT damage assessments: Gaza Strip](https://data.humdata.org/organization/unosat).

Mirrored release: **see collection.json `updated`**.

License: [CC BY-SA (as the source HDX datasets state it, no version)](https://opendefinition.org/licenses/cc-by-sa/). Every row in this slice carries its own `license` column, copied unchanged from the upstream combined table. Every row in this slice is CC-BY-SA. See the collection's own `table:row_count` for the current row count, not this note. The upstream's combined/damage-sites table otherwise mixes CC-BY-SA, CC-BY-4.0 and CC-BY-IGO-3.0 rows catalog-wide (confirmed by direct DuckDB query 2026-12-11) and always leaves out CC-BY-NC-SA rows, so `share-alike` is this catalog's correct class for every row this slice carries.

Attribution: *UNITAR-UNOSAT, satellite damage assessment for the Gaza Strip*

Cite as: *UNOSAT damage assessments: Gaza Strip.*

Changes from the source: this slice applies its own filter (event_code) to the upstream Portolan combined/damage-sites table, read over HTTP, and drops the upstream's own covering `bbox` column in favor of this file's own Hilbert-sort bbox. No column is renamed (the upstream's columns were already snake_case) and no geometry is rebuilt: geometry is carried unchanged from the upstream's own GeoParquet geometry column. No PMTiles are generated yet; that is pending the maintainer's style checkpoint (AGENTS.md). No column in this collection is marked *Derived.*: every value is exactly as the upstream Portolan mirror publishes it.
The producer does not endorse this mirror.

# Copernicus EMS damage grading: conflict activations

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/copernicus-ems-conflict/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [Copernicus EMS Terms and Conditions](https://mapping.emergency.copernicus.eu/terms-and-conditions/).

## What this is

Building and structure-level damage grading from Copernicus Emergency
Management Service (EMS) **Rapid Mapping**, for the conflict-related
activations that published a `GRADING` product. See AGENTS.md for exactly
how "conflict-related" was decided and how the 20 source files this
collection draws from were found and combined: the short version is that
Copernicus EMS's own activations API lists 14 Rapid Mapping activations
whose own category or activation text names a conflict, and only 3 of
those 14 ever produced the building-level `GRADING` damage layer this
collection carries (the other 11 published only crisis-area delineations
or pre-event basemaps, not a damage classification, and are not mirrored
here).

## What a row is

One row is one structure (a building footprint, or in one activation's
case a point) that a Copernicus EMS imagery analyst individually graded
from a satellite image.

## Coverage

| Measure | Value |
|---|---|
| Rows | 46,160 |
| With a position | 46,160 |
| Activations | 3 |
| With an image date | 42,312 (91.7%) |
| Image date range | 2014-02-18 to 2014-10-03 (dated rows only) |

By activation and area of interest:

| Activation | Name | Area of interest | Rows |
|---|---|---|---:|
| EMSR071 | Conflict in Bangui, Central African Republic | Bangui | 35,720 |
| EMSR103 | Agriculture Assessment in the Gaza Strip | Gaza Strip | 7,013 |
| EMSR341 | Internally Displaced People in Rann, Nigeria | El Beid | 69 |
| EMSR341 | Internally Displaced People in Rann, Nigeria | Rann | 3,358 |

By damage class:

| Damage class | Rows |
|---|---:|
| NULL (not individually assessed) | 35,152 |
| no_damage | 5,674 |
| destroyed | 3,502 |
| damaged | 1,832 |

## Two producer vocabularies, one derived `damage_class`

EMSR071 and EMSR103 use Copernicus EMS's `grading` field (`Totally
Affected` through `Not Affected`, or `Null`). EMSR341 uses a different,
later EMS layer with a `damage_gra` field (`Destroyed` through `No visible
damage`, or `Not Analysed`). Both are carried verbatim in
`source_damage_label`, with `source_damage_field` naming which producer
column each came from. `damage_class` is this collection's own derived
3-tier normalization (`destroyed`, `damaged`, `no_damage`) across the two
vocabularies, so a reader can compare all 3 activations at once; see
AGENTS.md for the exact mapping. NULL in `damage_class` means the producer
marked the structure "not individually assessed" (its own `Null` or `Not
Analysed` value), not "no damage".

## Quirks

- **Mixed geometry.** EMSR071, EMSR103 and EMSR341's El Beid area of
  interest are MultiPolygon building footprints. EMSR341's Rann area of
  interest is Point: the producer mapped Rann's damaged structures as
  points, and this collection does not convert one geometry type to the
  other.
- **`event_date` is NULL for EMSR341.** Its own shapefiles carry no date
  field at all. It is also NULL for any EMSR071/EMSR103 row whose own
  `ext_date` field was empty in the source.
- **EMSR103's `DETAIL06` product is not in this collection.** Its zip
  holds a plain `settlements_poly` layer with no `_grading` suffix: no
  damage classification that monitoring round, confirmed by reading the
  zip itself.
- **No `fatalities` column.** Copernicus EMS's damage-grading products
  carry no casualty information; this catalog does not estimate one.

## What this must not be used for

Do not use this collection to target anything or anyone. Every row is a
satellite-identified structure in an active or recent conflict zone, as a
Copernicus EMS analyst graded it from imagery; this catalog has not
verified any position or grade. Do not geocode anything in this collection
more precisely than Copernicus EMS already did.

## Licence

License: [Copernicus EMS Terms and Conditions](https://mapping.emergency.copernicus.eu/terms-and-conditions/).

## Where to fix the data

A Copernicus EMS grading error belongs with Copernicus EMS, through
[emergency.copernicus.eu/help-support](https://emergency.copernicus.eu/help-support/).
A filtering, scope or conversion error in this mirror belongs in
[an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this repository.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`copernicus-ems-conflict.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/copernicus-ems-conflict/copernicus-ems-conflict.parquet) | 3.6 MB |
| PMTiles | [`copernicus-ems-conflict.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/copernicus-ems-conflict/copernicus-ems-conflict.pmtiles) | 1.1 MB |

Row count: 46,160 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Damage class (default) | Colour by `damage_class`: destroyed (darkest red), damaged, no visible damage. Gray marks a structure the producer did not individually assess (`Null`/`Not Analysed`, carried as NULL here). The default: this is the one column every reader of a damage-assessment collection wants first. |
| Activation | Colour by `activation_code`: which Copernicus EMS activation (EMSR071, EMSR103 or EMSR341) this row came from. |
| Area of interest | Colour by `aoi_name`: separates EMSR341's 2 AOIs (El Beid and Rann) and shows each activation's own mapped extent. |
| Structure type | Colour by `settlement_type`: the producer's own structure classification (residential, non-residential, and finer classes where EMSR071/103 give one). Gray where NULL. |

## Source and license

Producer: [Copernicus Emergency Management Service, European Union](https://emergency.copernicus.eu/).
Original source: [Copernicus EMS rapid mapping, conflict activations](https://rapidmapping.emergency.copernicus.eu/).
Original files:

- [Copernicus EMS activations API (used to find every conflict-related EMSR activation and its products)](https://mapping.emergency.copernicus.eu/activations/api/activations/)

Mirrored release: **EMSR071 (2013/14), EMSR103 (2014), EMSR341 (2017/19); all 3 activations are closed**.

License: [Copernicus EMS Terms and Conditions](https://mapping.emergency.copernicus.eu/terms-and-conditions/). The dossier's original terms URL (emergency.copernicus.eu/mapping/ems/term-use-service-copernicus-ems-rapid-mapping-services) still 404s, confirmed again 2026-12-11: that whole legacy emergency.copernicus.eu/mapping/ path is gone (its own root now 404s). The live terms page is on the NEW site, https://mapping.emergency.copernicus.eu/terms-and-conditions/ (confirmed 200, fetched 2026-12-11). Its own wording covers 'the On-Demand Mapping (Rapid Mapping and Risk & Recovery Mapping)' as one umbrella, so it covers EMSR (Rapid Mapping) activations, not only EMSN. Key clauses, quoted: data is provided under 'free, full and open access' citing 'Regulations (EU) No 2021/696'; allowed uses explicitly include '(b) distribution; (c) communication to the public'; redistribution requires informing recipients of the data's source 'by using the following the Citation Guidelines' (that guidelines page, /about/citations-guidelines/, 404s as of 2026-12-11); and 'the use of the data ... shall not confer any intellectual property rights or other proprietary right to the user.' No Article-53 access restriction was found blocking this catalog's 3 mirrored activations: their vector products downloaded with a plain unauthenticated GET from the producer's own public S3-backed download endpoint (cems-mapping-website.s3.eu-west-1.amazonaws.com/static/activations/<code>/...), confirmed 2026-12-11 for all 3. A separate, newer dashboard API (rapidmapping.emergency.copernicus.eu/backend/dashboard-api/public-activations/) does return 403 'Authentication credentials were not provided' for these (and other, non-conflict) older activation codes, but that is this one API endpoint's own coverage window (confirmed: it only serves activations EMSR656 and newer), not a redistribution restriction on the actual data, and this builder does not use that endpoint. Standard attribution format, confirmed by example: 'Copernicus Emergency Management Service (© [year] European Union), EMSRnnn'.

Attribution: *Copernicus Emergency Management Service (© European Union), activations EMSR071, EMSR103, EMSR341*

Cite as: *Copernicus Emergency Management Service (© European Union), Rapid Mapping activations EMSR071, EMSR103, EMSR341 (https://mapping.emergency.copernicus.eu/activations/<code>/). Exact attribution format '(c) [year] European Union, EMSRnnn' per Copernicus EMS's own published usage (confirmed by example, 2026-12-11); no single fixed citation string was found on the Terms and Conditions page itself, which instead points to a Citation Guidelines page that 404s.*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

# Research: signals (fires, alerts) and damage assessments

Research date: 2026-12-11. Tags: **[A]**, **[R]**, **UNVERIFIED**.
UNOSAT and FIRMS are slices of existing Portolan catalogs. See
[../registry-reuse.md](../registry-reuse.md).

## FIRMS conflict fires (slice, open, tier 1)

- Upstream:
  https://data.source.coop/portolan-mirrors/firms-catalog/detections/collection.json
  **[A]**. MODIS from 2000-11 and VIIRS from 2012. Partitioned by year,
  with near-real-time data refreshed hourly. CC0-1.0.
- Columns **[A]**:
  - time: `acq_datetime`, `acq_date`;
  - instrument: `sensor`, `satellite`, `instrument`;
  - quality: `quality`, `version`, `confidence`, `confidence_pct`;
  - brightness: `brightness`, `bright_t31`, `bright_ti4`, `bright_ti5`;
  - footprint: `scan`, `track`;
  - `frp`, `daynight`, `type`.
- Upstream assets **[A]**:
  - H3 aggregates `alltime-r5.parquet`, `alltime-r8.parquet` and
    `alltime-r10.parquet`;
  - `fire-latest.pmtiles`;
  - styles `default`, `avg-frp` and `day-night`.
- Slice: VIIRS only, at 375 m, for conflict zones from each conflict's
  start date:

  | Zone | Start | Bbox (proposed; refine to the admin boundaries) |
  |---|---|---|
  | Ukraine and western Russia | 2022-02-24 | 22, 44, 41, 53 |
  | Gaza, Israel, Lebanon | 2023-10-07 | 34, 29.4, 36.7, 34.7 |
  | Sudan | 2023-04-15 | 21.8, 8.6, 38.6, 22.3 |
  | Myanmar | 2021-02-01 | 92.2, 9.6, 101.2, 28.6 |

  Exclude `type` values that are not vegetation fire where FIRMS flags
  static sources. Check the code list in the upstream AGENTS.md.
  Agricultural burning dominates fire counts in Ukraine's farmland. The
  Economist's war-fire model (https://github.com/TheEconomist/the-economist-war-fire-model,
  MIT **[A]**) separates war-related fires from the baseline. Read its
  method, and consider an `excess_vs_baseline` flag. The model's output
  data files are unchecked.
- The FIRMS terms page was not readable (403). The upstream catalog states
  CC0-1.0. Follow the upstream.

## UNOSAT damage (slice, share-alike or open, tier 1 to 2)

- Upstream: https://data.source.coop/portolan-mirrors/unosat/catalog.json
  **[A]**. `combined/damage-sites` holds the damage points from 119 events
  in one table, with a per-row `license`. The CC BY-NC-SA rows are left
  out. The `complex-emergencies/` subcatalogs hold 106 collections with
  their source columns.
- Event codes for the slices **[A]**, from the registry index:
  - Gaza: `CE20231007PSE` (damage-sites, other points, lines and
    polygons), `CE20210515PSE`, `CE20140715PSE`. The 2014 event is
    CC BY-NC-SA only.
  - Ukraine: `CE20220223UKR`, with damage areas and sites in a CC BY 3.0
    IGO variant and a CC BY-SA variant.
  - Sudan: `CE20230415SDN`, other polygons only in the registry. Check for
    newer events.
  - Syria: `CE20130604SYR`.
- License: HDX states CC BY-SA without a version for many layers, and
  CC BY 3.0 IGO for others. The research agents saw both on the Gaza
  records. Keep the per-row `license` column. The collection class is
  `share-alike`.
- Styles: damage class (destroyed, severe, moderate, possible),
  `sensor_date`, `assessment_epoch`, and change between epochs, where the
  same site appears in more than one assessment.

## Ukraine air-raid alerts (open, tier 2)

- https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset. MIT
  **[A]**. Four CSV files: official and volunteer, each in English and
  Ukrainian. Rows by oblast, raion or hromada name. Updated daily by a
  GitHub Action. The start date is not stated in the README.
- Upstream feeds (the ukrainealarm API, eTryvoga) may carry their own
  terms **UNVERIFIED**.
- Geometry: join to Fieldmaps subnational ADM1, ADM2 and ADM3 for Ukraine
  (reference collection) by name. Build a name crosswalk and report
  unmatched names.
- The collection is polygons, with alert hours and counts per admin area
  per month, plus the raw alert table as a tabular asset.

## Copernicus EMS (tier 3)

- Rapid-mapping activations. Vector (SHP, GeoJSON) and COG. Credit
  "Copernicus Emergency Management Service (© European Union), EMSRnnn".
  Some activations are restricted under Article 53 of Regulation (EU)
  2021/696 **[R]**. The official terms page was not read.
- The public API needs an activation code
  (`rapidmapping.emergency.copernicus.eu/backend/dashboard-api/public-activations/?code=EMSRnnn`)
  **[A]**. Few activations are for conflict.

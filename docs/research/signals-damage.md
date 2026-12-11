# Research: signals (fires, alerts) and damage assessments

Research date: 2026-12-11. Verification pass: 2026-12-11. Tags: **[A]**,
**[R]**, **UNVERIFIED**. UNOSAT and FIRMS are slices of existing Portolan
catalogs. See [../registry-reuse.md](../registry-reuse.md).

## FIRMS conflict fires (slice, open, tier 1)

- Upstream, re-fetched 2026-12-11:
  https://data.source.coop/portolan-mirrors/firms-catalog/detections/collection.json
  **[A]**. `id` is `detections`, `updated` is `2026-12-11T12:07:47Z`.
  Providers: NASA LANCE FIRMS (producer, licensor), Portolan Mirrors
  (host). License stated directly on the collection: `CC0-1.0` **[A]**.
  Spatial extent roughly global (-179.9999, -89.6907, 179.9988, 87.4687);
  temporal extent 2000-11-01 to the fetch date, confirming MODIS from
  2000-11 and VIIRS from 2012-01 (VIIRS_SNPP), 2018-04 (VIIRS_NOAA20) and
  2024-01 (VIIRS_NOAA21), per the upstream AGENTS.md sensor table **[A]**.
- Partition, confirmed by reading the collection's `item` links: Hive-style
  by `year` only, 27 STAC items (`./year=2000/2000.json` through
  `./year=2026/2026.json`). Each item's `data` asset is
  `detections/year=<YYYY>/detections.parquet`, hive-partitioned on `year`,
  one row per detection, rows ordered along a Hilbert curve within the
  year. The upstream AGENTS.md warns that `year=` prunes whole files but a
  date filter alone does not prune row groups, because the sort is purely
  spatial **[A]**.
- Columns, confirmed from the collection's `table:columns` (19 entries,
  matched against a `DESCRIBE` of the 2024 item's `table:columns` too)
  **[A]**:
  - time: `acq_datetime`, `acq_date`;
  - instrument: `sensor`, `satellite`, `instrument`;
  - quality: `quality`, `version`, `confidence`, `confidence_pct`;
  - brightness: `brightness`, `bright_t31`, `bright_ti4`, `bright_ti5`;
  - footprint: `scan`, `track`;
  - `frp`, `daynight`, `type`, `geometry`.
- Upstream assets, confirmed from the collection JSON's `assets` block
  **[A]**:
  - **A5** hexagonal-grid aggregates (not H3, correcting an earlier draft
    of this dossier and of registry-reuse.md) at resolutions 5, 8 and 10:
    `alltime-r5.parquet`, `alltime-r8.parquet`, `alltime-r10.parquet`;
  - `fire-latest.pmtiles`;
  - styles `default`, `avg-frp` and `day-night` (three styles, all three
    confirmed present).
- `type` code list, confirmed from the upstream AGENTS.md **[A]**: `0`
  vegetation fire, `1` active volcano, `2` other static land source (gas
  flares, industrial heat), `3` offshore. `type` is **NULL for every
  near-real-time (NRT) row** — the FIRMS FAQ states NRT "does not
  attribute the static sources/inferred hotspot 'type'", and the upstream
  warns that `WHERE type = 0` alone silently drops all recent data. The
  slice filter must read `type = 0 OR type IS NULL`.
- Slice: VIIRS only, at 375 m, for conflict zones from each conflict's
  start date:

  | Zone | Start | Bbox |
  |---|---|---|
  | Ukraine and western Russia | 2022-02-24 | 22, 44, 41, 53 |
  | Gaza, Israel, Lebanon | 2023-10-07 | 34, 29.4, 36.7, 34.7 |
  | Sudan | 2023-04-15 | 21.8, 8.6, 38.6, 22.3 |
  | Myanmar | 2021-02-01 | 92.2, 9.6, 101.2, 28.6 |

  These bboxes are precise numbers, so the filter is reproducible, but
  **their provenance could not be verified**: they are hand-drawn
  rectangles from the original scaffolding pass, with no cited admin-
  boundary source. A builder should refine each one against Fieldmaps
  ADM0/ADM1 polygons (the `reference` entry in
  [../registry-reuse.md](../registry-reuse.md)) before the first build,
  and record the refined boxes and their source in this collection's
  AGENTS.md.

  Agricultural burning dominates fire counts in Ukraine's farmland. The
  Economist's war-fire model (https://github.com/TheEconomist/the-economist-war-fire-model,
  MIT **[A]**) separates war-related fires from the baseline. Read its
  method, and consider an `excess_vs_baseline` flag. The model's output
  data files are unchecked.
- The FIRMS terms page at firms.modaps.eosdis.nasa.gov was not readable
  (403) in the original research pass, and was not re-tried in this
  verification pass since the upstream Portolan collection now gives a
  clean, attested `CC0-1.0` directly on its own `collection.json`
  (confirmed 2026-12-11). Follow the upstream Portolan catalog's license
  statement, per the brief's rule that a slice keeps the upstream
  (Portolan) license.

## UNOSAT damage (slice, share-alike or open, tier 1 to 2)

- Upstream: https://data.source.coop/portolan-mirrors/unosat/catalog.json
  **[A]**, re-fetched 2026-12-11. `updated` is `2026-11-22T09:39:08Z`.
  `combined/damage-sites`
  (https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/collection.json,
  `updated` `2026-11-22T09:39:07Z`) holds the damage points from 119
  events in one table (confirmed: its README states "from 119 per-event
  collections"), with a per-row `license`. The CC BY-NC-SA 3.0
  collections (20 of them, per the collection's own README) are left out.
  The `complex-emergencies/` catalog has **17 event subcatalogs**, each
  holding one collection per layer family (`damage-sites`, `damage-areas`,
  `other-points`, `other-lines`, `other-polygons`, `shelters`,
  `shelter-areas`, `analysis-extent`, and more), so the true number of
  leaf collections across all 17 events is well above 17 but is not 106 as
  an earlier pass of this dossier stated; that figure could not be
  reproduced and should not be repeated without a direct count.
- `combined/damage-sites` has **14** `table:columns`, not 13 as an earlier
  pass of this dossier and of registry-reuse.md said: `event`,
  `event_code`, `collection`, `source_layer`, `source_file`, `license`,
  `damage_class`, `damage_class_code`, `sensor_date`, `sensor`,
  `confidence`, `assessment_epoch`, `geometry`, and a `bbox` struct column
  that the earlier count omitted. Confirmed both from the collection
  JSON's `table:columns` and from a DuckDB `DESCRIBE` against the live
  `damage-sites.parquet`.
- Event codes for the slices, re-verified 2026-12-11 by querying the live
  parquet directly (`SELECT event_code, event, license, count(*) ... WHERE
  event_code LIKE '%PSE%' OR '%UKR%' OR '%SDN%' OR '%SYR%' GROUP BY ALL`):
  - **Gaza**: `CE20231007PSE` (801,187 point rows, CC-BY-SA) and
    `CE20210515PSE` (3,375 point rows, CC-BY-SA) are both present in
    `combined/damage-sites`. `CE20140715PSE` (2014) is **not** present
    there and must never be added: its subcatalog
    (`complex-emergencies/ce20140715pse/`) confirmed its `damage-sites`
    and `damage-areas` collections are both `CC-BY-NC-SA-3.0` only (fetched
    both collection.json files directly). For a damage-area polygon layer,
    `CE20231007PSE` has no `damage-areas` family; its polygon layer is
    `ce20231007pse-other-polygons` (license field `other`, but its
    `license` link resolves to `https://opendefinition.org/licenses/cc-by-sa/`,
    i.e. CC BY-SA). `CE20210515PSE`'s subcatalog has only a `damage-sites`
    collection, no separate polygon layer.
  - **Ukraine**: `CE20220223UKR` is present in `combined/damage-sites` as
    15,754 rows: 10,720 CC-BY-SA and 5,034 CC-BY-3.0-IGO, both already
    merged into the combined table. Its subcatalog separately publishes
    damage-area polygons as two per-license collections,
    `ce20220223ukr-damage-areas-cc_by_igo_3_0` (license CC-BY-3.0-IGO) and
    `ce20220223ukr-damage-areas-cc_by_sa` (license CC-BY-SA); both are
    open enough to add.
  - **Sudan**: `CE20230415SDN` is **not** in `combined/damage-sites` at
    all (the query above returned zero rows for it; the only Sudan row
    present under that event-code pattern is the unrelated flood event
    `FL20240826SDN`). The only UNOSAT layer for this event is
    `complex-emergencies/ce20230415sdn/ce20230415sdn-other-polygons/collection.json`:
    23,646 polygon features of damaged structures in El Fasher, North
    Darfur, from the "El Fasher Damage Assessment Overview" HDX dataset.
    License field `other`, license link CC BY-SA. `tools/sources.d/damage-assessments.json`
    has been corrected to read this collection directly instead of
    `combined/damage-sites`.
  - **Syria**: `CE20130604SYR` is present in `combined/damage-sites` as
    315,025 point rows, all CC-BY-SA. Its subcatalog also has a
    CC-BY-NC-SA-3.0 `damage-sites` variant
    (`ce20130604syr-damage-sites-cc_by_nc_sa_3_0-epsg_4326`), which is
    correctly excluded from the combined table, and two open damage-area
    polygon collections, `ce20130604syr-damage-areas-cc_by_4_0` (license
    CC-BY-4.0) and `ce20130604syr-damage-areas-cc_by_sa` (license
    CC-BY-SA); there is no NC-SA damage-areas variant for this event. The
    subcatalog's shelter and shelter-area layers are mixed CC-BY-SA and
    CC-BY-NC-SA-3.0 and are out of scope for a damage slice.
- **License, confirmed by direct query** 2026-12-11:
  `SELECT license, count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/damage-sites.parquet') GROUP BY license`
  returned exactly three distinct values: `CC-BY-SA` (5,904,391 rows),
  `CC-BY-4.0` (6,580 rows), `CC-BY-IGO-3.0` (5,034 rows). No `CC-BY-NC-SA`
  rows are present, confirming the upstream's own claim ("CC BY-NC-SA rows
  already left out"). This supports `license_class: share-alike` on all
  four slice entries, since CC-BY-SA is the most restrictive of the three
  licenses actually in the data. Keep the per-row `license` column on
  every slice, as the brief requires.
- Styles: damage class (destroyed, severe, moderate, possible),
  `sensor_date`, `assessment_epoch`, and change between epochs, where the
  same site appears in more than one assessment.
- **Damage classification code list.** The upstream's own
  `combined/damage-sites` README and AGENTS.md state plainly, in their own
  words, that there is **no single UNOSAT-wide code list**: `damage_class`
  "is the label decoded from the source geodatabase domain where one
  exists, else the raw text", it is **null** "where the source holds a
  numeric code with no domain to decode it", and "Class labels are not
  normalized across events: UNOSAT's domains and text exports spell the
  same class in different ways (for example, Destroyed and Completely
  Destroyed)". This is attested directly from the upstream Portolan
  catalog's own documentation, fetched 2026-12-11. Separately, UNOSAT's
  individual product documentation (for example its Gaza Strip
  comprehensive damage assessment one-pagers, and the field domains on its
  own ArcGIS REST services at `unosatgis.cern.ch`) commonly uses a
  four-tier scheme — Destroyed, Severe Damage, Moderate Damage, Possible
  Damage — and the IWG-SEM "Guidelines on Building Damage Assessment"
  (https://www.un-spider.org/sites/default/files/IWG_SEM_Guidelines_Building%20Damage%20Assessment_v1.0.pdf)
  documents a similar scale for the satellite-emergency-mapping community
  UNOSAT belongs to. **This could not be fully verified**: the IWG-SEM PDF
  downloaded corrupted (xref/stream errors in `pdftotext`, and the Read
  tool reported it invalid) and could not be re-fetched as text; the
  `unosatgis.cern.ch` ArcGIS REST endpoint has an expired TLS certificate
  and could not be fetched; and the UNOSAT-authored Gaza one-pager PDFs
  returned 404 and 403 from `unhabitat.org` and `un.org` respectively. A
  general web search corroborated the four-tier scheme and rough
  thresholds (destroyed/severe up to 100% of housing units, moderate
  around 50%, possible around 20%, or within distance thresholds of a
  crater or another damaged building) but that search result is not a
  primary source and should not be cited as one. **Conclusion: no single,
  fetchable UNOSAT-wide damage-class codebook was found.** A builder
  decoding `damage_class_code` should rely on the per-row `damage_class`
  text already decoded by the upstream mirror (per its stated process
  above) rather than inventing a cross-event crosswalk, and should retry
  the IWG-SEM and UNOSAT one-pager links before claiming a citation for
  any four-tier scheme used in this catalog's own docs.

## Ukraine air-raid alerts (open, tier 2)

- https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset. MIT
  **[A]**. Four CSV files: official and volunteer, each in English and
  Ukrainian. Rows by oblast, raion or hromada name. Updated daily by a
  GitHub Action. The start date is not stated in the README.
- Upstream feeds (the ukrainealarm API, eTryvoga) may carry their own
  terms. **Could not verify**: this dossier is scoped to the FIRMS and
  UNOSAT slices for this verification pass; the ukrainealarm (alerts.in.ua)
  API requires an approved application and token to read its terms in
  full, and a general web search (2026-12-11) found only that "terms must
  be carefully read as approval of these conditions affects the decision
  to grant an API token", with no terms text itself returned. This item
  is out of scope for the `mode: mirror` `ukraine-air-raid-alerts` entry's
  stated MIT-licensed GitHub dataset, which is a downstream republication,
  not the live API. Check the live API terms separately before building
  anything that reads it directly.
- Geometry: join to Fieldmaps subnational ADM1, ADM2 and ADM3 for Ukraine
  (reference collection) by name. Build a name crosswalk and report
  unmatched names.
- The collection is polygons, with alert hours and counts per admin area
  per month, plus the raw alert table as a tabular asset.

## Copernicus EMS (tier 3)

- Rapid-mapping activations. Vector (SHP, GeoJSON) and COG. Credit
  "Copernicus Emergency Management Service (© European Union), EMSRnnn".
  Some activations are restricted under Article 53 of Regulation (EU)
  2021/696 **[R]**. **Could not verify**: the official terms page was not
  read in the original research pass. In this verification pass, a guess
  at the terms URL
  (`https://emergency.copernicus.eu/mapping/ems/term-use-service-copernicus-ems-rapid-mapping-services`)
  returned HTTP 404 on 2026-12-11. This collection is out of this pass's
  scope (tier 3, `mode: mirror`, not a slice of an existing Portolan
  catalog), so no further attempt was made. Locate the current terms URL
  on emergency.copernicus.eu before building this collection.
- The public API needs an activation code
  (`rapidmapping.emergency.copernicus.eu/backend/dashboard-api/public-activations/?code=EMSRnnn`)
  **[A]**. Few activations are for conflict.

# FIRMS conflict-zone fire detections (VIIRS slice)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/signals/firms-conflict-fires/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/).

## What a row is

One VIIRS active-fire detection: a 375 m pixel a NASA satellite flagged as
burning on one overpass. This is the upstream FIRMS archive's own unit, carried
through unchanged. See the **Licence** and **what this must not be used for**
sections below before reading anything into a single row.

## This is a slice, not a mirror

This collection reads
[detections](https://data.source.coop/portolan-mirrors/firms-catalog/detections/collection.json), the FIRMS Portolan catalog at
`portolan-mirrors/firms-catalog`, which already hosts the full, global
MODIS and VIIRS archive back to 2000. This catalog does not mirror that
archive: it keeps only VIIRS rows inside 4 conflict-zone bounding boxes, from
each zone's documented start date, dropping everything else. The full
archive, its A5 hex-grid aggregates and its own styles stay at the upstream
collection; use this slice only for the 4 zones below.

## The 4 zones, and why these 4

| Zone | From | Bbox (lon/lat) | Matches in this catalog |
|---|---|---|---|
| gaza-israel-lebanon | 2023-10-07 | (34.2188, 29.4906, 36.6237, 34.6921) | [unosat-gaza-damage](../../damage-assessments/unosat-gaza-damage/README.md) |
| ukraine | 2022-02-24 | (22.1371, 44.3846, 40.2278, 52.3797) | [unosat-ukraine-damage](../../damage-assessments/unosat-ukraine-damage/README.md) |
| sudan | 2023-04-15 | (21.8146, 8.6825, 38.8468, 22.2249) | [unosat-sudan-damage](../../damage-assessments/unosat-sudan-damage/README.md) |
| syria | 2013-06-04 | (35.6136, 32.3111, 42.3763, 37.3206) | [unosat-syria-damage](../../damage-assessments/unosat-syria-damage/README.md) |

Each zone is exactly one of the 4 areas `tools/sources.d/damage-assessments.json`
already slices from UNOSAT (Gaza, Ukraine, Sudan, Syria), so a fire here can be
read beside a damage assessment this same catalog hosts, which is the reason
this catalog exists at all (root AGENTS.md: "put OSINT layers in one place, on
one map, joined to each other"). Each zone's start date is the start date
already recorded for the matching UNOSAT event code. **Myanmar**, in an earlier
scaffold draft of this entry, was dropped: no conflict-events or
damage-assessments collection in this catalog covers Myanmar, built or
planned, so a Myanmar fire row would join to nothing else here. A global,
unfiltered copy of the upstream was rejected outright: the upstream holds
hundreds of millions of rows, this catalog's brief requires a slice to stay a
slice, and the maintainer's disk is short of space.

Each bbox was checked against the Fieldmaps subnational admin-boundary
catalog (`ref-fieldmaps-admin` in `tools/sources.d/reference.json`); see
AGENTS.md for the exact query. A row inside more than one zone's box (the
Gaza/Israel/Lebanon and Syria boxes touch near the Golan Heights) is labelled
with the first match in that table's order.

## A fire is not a conflict event

**A detection is a thermal signal, nothing more.** Agriculture, industry and
wildfire all register on this sensor. Every row here sits within
5000 metres and 7 days of an event that this catalog
reports, and the `anchor_collection`, `anchor_distance_m` and
`anchor_days_offset` columns name that event. **That is a filter, and it is
not proof.** A farm fire can sit beside a reported event by chance, and the
chance grows where fires are common anyway.

Nearness is not cause. This catalog has verified no detection as
conflict-related or as struck. Read a row as "the satellite saw heat near a
place and a day that somebody reported". Read nothing more into it.

An earlier version of this collection filtered by a bounding box, a start
date and the sensor. Nothing in that filter was about conflict, so the Sudan
box held every vegetation fire in Sudan. That version held 7,231,852 rows,
and 76% of them were Sudanese seasonal burning. The present filter keeps
127,209 rows. **Ukraine is the largest zone, 102,462 rows
(81%).**

Row counts are still not a measure of conflict intensity. A zone with more
reported events gives more anchors, so it keeps more fires.

## Coverage

| Measure | Value |
|---|---|
| Detections | 127,209 |
| Zones | 4 |
| Date range | 2013-06-04 to 2026-12-10 |

By zone:

| Zone | Detections | From | To | Mean FRP (MW) |
|---|---|---|---|---|
| ukraine | 102,462 | 2022-02-24 | 2026-12-08 | 6.7 |
| syria | 16,219 | 2013-06-04 | 2026-12-10 | 9.1 |
| sudan | 4,770 | 2023-04-15 | 2026-12-08 | 8.1 |
| gaza-israel-lebanon | 3,758 | 2023-10-07 | 2026-12-02 | 7.1 |

Sensor: VIIRS_SNPP (51,750), VIIRS_NOAA20 (45,168), VIIRS_NOAA21 (30,291). Quality: sp (95,886), nrt (31,323). Type: vegetation fire (95,886), NRT, unattributed (31,323).

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **`type` keeps NULL rows on purpose.** Every near-real-time row carries no
  `type` at all (FIRMS does not attribute it in near-real-time), so a filter
  of `type = 0` alone would silently drop the most recent months. This slice
  keeps `type = 0 OR type IS NULL`.
- **`zone`, `zone_start_date` and `acq_year` are derived**, not published by
  FIRMS. `zone` and `zone_start_date` record which of the 4 boxes above a row
  matched and the date that box's filter started from. `acq_year` is the year
  of `acq_date` as a plain integer, so the year map style can paint by a real
  column instead of a date string.
- **MODIS rows are dropped.** This slice is VIIRS-only (375 m); the upstream
  also carries MODIS (1 km, back to 2000), which this slice never reads.
- **No row-group pruning.** The upstream's native GeoParquet geometry column
  gave this builder no row-group skip on the bbox filter (measured: a single
  zone, single year took about 3.5 minutes over a roughly 1 GB file, close to
  a full scan). The build still reads only the 2013-2026 year files (2013 is
  the earliest zone start), never the full 2000-2026 archive.

## What this must not be used for

Do not use this collection to target anything or anyone, and do not read a
row as a confirmed strike, an attack, or any other verified event. It
records where a satellite saw heat, nothing about why. Positions are the
upstream sensor's own pixel centres, not independently verified by this
catalog.

## Where to fix the data

A problem with a detection itself belongs with the upstream FIRMS Portolan
catalog (its own issue tracker, linked from
[detections](https://data.source.coop/portolan-mirrors/firms-catalog/detections/collection.json)) or with NASA FIRMS directly. A problem
with this slice's filter, zones or conversion belongs in
[an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this repository.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`firms-conflict-fires.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/signals/firms-conflict-fires/firms-conflict-fires.parquet) | 5.1 MB |
| PMTiles | [`firms-conflict-fires.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/signals/firms-conflict-fires/firms-conflict-fires.pmtiles) | 12.6 MB |

Row count: 127,209 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Conflict zone (default) | Colour by `zone`. The default. Every row sits near an event that this catalog reports, so the pattern follows the fighting and not the farming (see the README "A fire is not a conflict event"). Nearness to a reported event is not proof that the event started the fire. Do not read a count as a measure of conflict intensity. A zone with more reported events keeps more fires. |
| Fire radiative power | Step by `frp` in megawatts, bands 5, 15, 30, 75, 200. frp is heavily skewed (median 5.36, max 1456.64 at build time); these bands split the data rather than using even intervals. A fire detection is a thermal anomaly, not a confirmed strike, so a high value marks a hotter fire, never a bigger attack. |
| Confidence | Colour by `confidence`: low, nominal, high, VIIRS's own category. Meant for filtering, not for weighting a detection's severity. |
| Day or night | Colour by `daynight`. A night detection is read against a cleaner thermal background, so day and night counts are not directly comparable. |
| Year | Colour by `acq_year`, the derived year of `acq_date`, 2013 to 2026. 2026 is a partial year as of this build. |
| Sensor | Colour by `sensor`: the 3 VIIRS platforms (Suomi-NPP, NOAA-20, NOAA-21), each with its own overpass times. |

## Source and license

Producer: [NASA LANCE FIRMS](https://firms.modaps.eosdis.nasa.gov/).
Original source: [NASA FIRMS VIIRS detections in conflict zones](https://firms.modaps.eosdis.nasa.gov/).

Mirrored release: **see collection.json `updated`**.

License: [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). 

Attribution: *We acknowledge the use of data and/or imagery from NASA's Fire Information for Resource Management System (FIRMS) part of NASA's Land, Atmosphere Near real-time Capability for Earth observations (LANCE) and NASA's Earth Science Data and Information System (ESDIS).*

Cite as: *NASA FIRMS VIIRS detections in conflict zones.*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

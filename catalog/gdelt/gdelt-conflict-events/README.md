# GDELT: conflict and political-violence events (CAMEO slice)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/gdelt/gdelt-conflict-events/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [GDELT terms of use](https://www.gdeltproject.org/about.html).

## What a row is

One GDELT 2.0 Events record whose CAMEO action is one of the conflict or
political-violence roots this collection keeps, and which GDELT assigned a
location to. GDELT is machine-coded from news text in over 100 languages,
updated every 15 minutes: **a row is a media report of an event, not a
verified incident**. The same real event often produces more than one row,
from different articles or different source languages, and GDELT's own
geocoding and actor identification make mistakes. This catalog has not
checked any row against the ground.

## Coverage

| Measure | Value |
|---|---|
| Events | 468,815 |
| Period built | 20261101000000 to 20261211190000 (see the builder's `PERIOD_START_TS`/`PERIOD_END_TS`) |
| Event date range | 2016-11-05 to 2026-12-11 |
| ISO3 countries | 230 (3,952 rows, 0.8%, matched no ISO3) |
| Distinct source URLs | 167,924 |
| Goldstein scale | -10.0 to -5.0, mean -7.89 |
| Mean tone | -5.05 |
| Articles per event | mean 4.4, max 400 |

Countries with the most events: USA (159,224), GBR (26,206), IND (25,559), ISR (22,891), RUS (13,728), NGA (13,454), IRN (12,602), AUS (11,235), PAK (10,416), CAN (10,304).

## Geo precision

**GDELT's position is a machine-assigned centroid, not a surveyed location.**
35.6% of the rows in this build sit on a country or province
(ADM1) centroid rather than a real place. Do not read a dot on a map as
"the event happened exactly here."

| `geo_precision` | Rows |
|---|---|
| locality | 301,987 (64.4%) |
| country | 89,585 (19.1%) |
| adm1 | 77,243 (16.5%) |

`geo_precision` is derived from GDELT's own `ActionGeo_Type` (see
`action_geo_type` in `table:columns`). GDELT's type never reaches this
catalog's `exact` or `adm2` values: the Event Codebook V2.0 defines only 5
match levels, and every one, even "city", is a landmark centroid rather than
the actor's or action's precise coordinate.

## The conflict slice

Every CAMEO root code (2-digit `EventRootCode`), its label from GDELT's own
[CAMEO.eventcodes.txt](https://www.gdeltproject.org/data/lookups/CAMEO.eventcodes.txt),
and why this collection keeps or drops it:

| Root | CAMEO label | In this slice | Why |
|---|---|---|---|
| 01 | MAKE PUBLIC STATEMENT | dropped | QuadClass 1, verbal, not conflictual |
| 02 | APPEAL | dropped | QuadClass 1 |
| 03 | EXPRESS INTENT TO COOPERATE | dropped | QuadClass 1 |
| 04 | CONSULT | dropped | QuadClass 1 |
| 05 | ENGAGE IN DIPLOMATIC COOPERATION | dropped | QuadClass 2 |
| 06 | ENGAGE IN MATERIAL COOPERATION | dropped | QuadClass 2 |
| 07 | PROVIDE AID | dropped | QuadClass 2 |
| 08 | YIELD | dropped | QuadClass 2 |
| 09 | INVESTIGATE | dropped | QuadClass 2, not conflictual |
| 10 | DEMAND | dropped | QuadClass 3, verbal dispute, no coercive or violent act |
| 11 | DISAPPROVE | dropped | QuadClass 3, verbal dispute |
| 12 | REJECT | dropped | QuadClass 3, verbal dispute |
| 13 | THREATEN | dropped | QuadClass 3, verbal dispute |
| 14 | PROTEST | kept | QuadClass 3; kept, protest is this slice's core |
| 15 | EXHIBIT FORCE POSTURE | dropped | QuadClass 4, but posturing/exercises, not an attack |
| 16 | REDUCE RELATIONS | dropped | QuadClass 4, but a diplomatic downgrade, not an incident |
| 17 | COERCE | kept | QuadClass 4; kept, a coercive act |
| 18 | ASSAULT | kept | QuadClass 4; kept, a violent act |
| 19 | FIGHT | kept | QuadClass 4; kept, a violent act |
| 20 | USE UNCONVENTIONAL MASS VIOLENCE | kept | QuadClass 4; kept, a violent act |

Root codes actually present in this build, with their row counts:

| Root | Label | Rows |
|---|---|---|
| 19 | FIGHT | 209,227 |
| 17 | COERCE | 178,226 |
| 18 | ASSAULT | 52,662 |
| 14 | PROTEST | 27,655 |
| 20 | USE UNCONVENTIONAL MASS VIOLENCE | 1,045 |

`QuadClass`, GDELT's own coarser grouping (Event Codebook V2.0), for
reference:

| QuadClass | Label | Rows |
|---|---|---|
| 3 | Verbal Conflict | 27,655 |
| 4 | Material Conflict | 441,160 |

## Quirks

- **No fatality count.** GDELT's Events table has no such field. `fatalities`
  is always NULL here. For a curated fatality count, see `ucdp-ged` (not yet
  built).
- **`event_id` is not a stable key across rebuilds of the full archive.**
  GDELT's own codebook warns `GlobalEventID` resets at the GDELT 1.0/2.0
  switchover and is not guaranteed to sort by date.
- **A built-for period, not the full archive.** This build covers
  20261101000000 to 20261211190000 only, for disk reasons (AGENTS.md
  "Environment notes"). The full 2015-present archive and the GDELT H3 grid
  are tracked by [issue #1](https://github.com/portolan-mirrors/osint-catalog/issues/1) and run in a cloud
  workspace.
- **`iso3` can be NULL.** GDELT's `ActionGeo_CountryCode` is FIPS 10-4, not
  ISO, and a small share of FIPS codes (disputed areas, small territories)
  have no match in the crosswalk this catalog uses.
- **Duplicates are expected.** The same real event is commonly reported, and
  so coded, more than once. `goldstein_scale` and `quad_class_desc` are
  per-CAMEO-code constants, not per-instance measures of severity.

## What this must not be used for

Do not use this collection to target anything or anyone. A row reports that
a news article described an event; it does not confirm the event happened as
described, and its position is frequently a country or province centroid,
not the real location. This catalog has not verified any row. For curated,
human-coded events, see `ucdp-ged` (not yet built) in the `conflict-events`
group.

## Where to fix the data

A coding or geocoding error belongs upstream, with the GDELT Project
(https://www.gdeltproject.org/contact.html). A conversion error in this
collection belongs in [an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this repository.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`gdelt-conflict-events.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/gdelt/gdelt-conflict-events/gdelt-conflict-events.parquet) | 17.0 MB |
| PMTiles | [`gdelt-conflict-events.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/gdelt/gdelt-conflict-events/gdelt-conflict-events.pmtiles) | 10.8 MB |

Row count: 468,815 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Geo precision (default) | Gray where the position is a country or province (ADM1) centroid, not a real place. Purple where GDELT resolved a locality. The default: 35.6% of rows sit on a centroid, and this is the only style that says so. |
| CAMEO root | Colour by the CAMEO root action: PROTEST, COERCE, ASSAULT, FIGHT or USE UNCONVENTIONAL MASS VIOLENCE, light to dark by severity. |
| QuadClass | Colour by GDELT's QuadClass. Only Verbal Conflict and Material Conflict occur: this slice keeps no verbal- or material-cooperation rows. |
| Goldstein scale | Step colour by the CAMEO event type's fixed Goldstein score. Every value in this slice runs -10 to -5. |
| Media attention | Step colour by the number of articles GDELT found for the event in its first 15-minute update. |
| Tone | Step colour by average sentiment tone. Bands centre on -5, this slice's mean tone, not on 0. |

## Source and license

Producer: [The GDELT Project](https://www.gdeltproject.org/).
Original source: [GDELT 2.0 events, CAMEO roots 14, 17-20, geolocated](https://www.gdeltproject.org/data.html).
Original files:

- [GDELT Event Database Data Format Codebook V2.0 (field order, QuadClass and ActionGeo_Type definitions; resolves 200, 381,630 bytes)](https://data.gdeltproject.org/documentation/GDELT-Event_Codebook-V2.0.pdf)
- [CAMEO event code to description lookup, used to label event_code/event_root_code (resolves 200, 310 codes, GDELT's own domain)](https://www.gdeltproject.org/data/lookups/CAMEO.eventcodes.txt)
- [CAMEO event code to Goldstein scale lookup, documents the per-code constant in goldstein_scale (resolves 200, 3,165 bytes)](https://www.gdeltproject.org/data/lookups/CAMEO.goldsteinscale.txt)
- [FIPS-to-ISO 3166 country code crosswalk, used to derive iso3 from GDELT's FIPS 10-4 ActionGeo_CountryCode (third-party, researched; verified resolves and parses 2026-12-11)](https://datahub.io/core/country-codes/_r/-/data/country-codes.csv)

Mirrored release: **see collection.json `updated`**.

License: [GDELT terms of use](https://www.gdeltproject.org/about.html). Confirmed 2026-12-11 on https://www.gdeltproject.org/about.html, exact text: 'You may redistribute, rehost, republish, and mirror any of the GDELT datasets in any form.' ... 'any use or redistribution of the data must include a citation to the GDELT Project and a link to this website (https://www.gdeltproject.org/).' The page also states: 'all datasets released by the GDELT Project are available for unlimited and unrestricted use for any academic, commercial, or governmental use of any kind without fee.' This supports license_class 'open': no restriction found beyond attribution and a link.

Attribution: *Source: The GDELT Project, gdeltproject.org. Event taxonomy: CAMEO (Conflict and Mediation Event Observations).*

Cite as: *The GDELT Project. GDELT 2.0 Event Database, CAMEO conflict/political-violence roots (14, 17-20), geolocated rows only. https://www.gdeltproject.org/*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

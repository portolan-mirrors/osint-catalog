# UCDP Candidate Events Dataset

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/).

## What a row is

One row per organized-violence event in the UCDP Candidate Events Dataset, the same GED schema published monthly, close to real time, ahead of the next annual GED release. Rows are preliminary: `code_status` marks which are still under review, and every row can be revised, replaced or dropped when UCDP folds it into the next annual GED. The annual, finalized version of this same schema
is [conflict-events/ucdp-ged](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/collection.json). A row here that UCDP
later finalizes is folded into that collection at the next annual release;
it is not carried forward from this one.

## Coverage

| Measure | Value |
|---|---|
| Events | 2,418 |
| With a position | 2,418 |
| Countries | 48 |
| Date range | 2026-04-19 to 2026-10-31 |
| Total fatalities (`best`, summed) | 13,420 |
| Mirrored release | `26.0.10` |

By type of violence: state-based 1,440, non-state 715, one-sided 263.

Countries with the most events: Yemen (North Yemen) (YEM, 262), Colombia (COL, 258), Ukraine (UKR, 257), Mexico (MEX, 242), Ethiopia (ETH, 231), Pakistan (PAK, 170), Nigeria (NGA, 146), Israel (ISR, 107).

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## This release is preliminary

UCDP's codebook: in the Candidate feed, `code_status` "distinguishes
between events that are still under review and events that have been
fully coded." In this release: Clear (1,351), Check dyad (749), Check deaths (178), Check vague or biased source (44), Check type of violence (39), Check geography (35), Check (20), Check incompatibility (2). Only 1,351 (55.9%)
of 2,418 rows are 'Clear'. A row under any other status can still
change before the next annual GED, including its location, its
fatality count, or whether it is included at all.

## geo_precision: mapped from UCDP's where_prec

AGENTS.md "The shared event core" normalizes every conflict-events
collection's location precision to one of `exact`, `locality`, `adm2`,
`adm1`, `country`. UCDP's own `where_prec` has seven codes
([GED Codebook v26.1](https://ucdp.uu.se/downloads/ged/ged261.pdf), where_prec field definition and
section 5.4.2), the same mapping `ucdp-ged` uses, with UCDP's own wording
for each code kept verbatim in `where_prec_desc`:

| UCDP `where_prec` | This catalog's `geo_precision` | Rows in this release |
|---|---|---|
| 1 | exact | 1,293 (53.5%) |
| 2 | locality | 543 (22.5%) |
| 3 | adm2 | 307 (12.7%) |
| 4 | adm1 | 110 (4.5%) |
| 5 | NULL (linear feature or fuzzy polygon) | 152 (6.3%) |
| 6 | country | 12 (0.5%) |
| 7 | NULL (at sea or in the air) | 1 (0.0%) |

Codes 5 and 7 become NULL rather than a guess. Code 5 is a linear feature
(a river, a border, a long road) or a fuzzy, informally-bounded polygon:
finer than a province but not a known point, district or province, so it
has no tier in this catalog's five-value scale. Code 7 is an estimated
position at sea or in the air: not an administrative precision at all.
Both keep their raw `where_prec` code and UCDP's own description in
`where_prec_desc`; only the normalized `geo_precision` is NULL.

A `country`-precision row (`where_prec` 6) is UCDP's own country centroid.
This catalog does not geocode it any more precisely than UCDP did.

## Quirks

- **Preliminary, not final.** See "This release is preliminary" above.
  `ucdp_version` records which Candidate snapshot a row came from.
- **`best` is the sum of its parts.** `best` = `deaths_a` + `deaths_b` +
  `deaths_civilians` + `deaths_unknown`, always. `fatalities` copies `best`.
  `high` and `low` are UCDP's reliability bounds around it.
- **`country` is not an ISO name.** UCDP uses Gleditsch-and-Ward-style
  names and keeps some historical names in parentheses, e.g.
  `DR Congo (Zaire)`, `Myanmar (Burma)`. `iso3` is this catalog's hand-built
  mapping; see `tools/collections/ucdp_common.py` `ISO3_BY_COUNTRY`.
- **`source_url` is always NULL.** UCDP cites a source by name, publishing
  office and date, never by URL.
- **`event_date` is `date_start`, not a midpoint.** UCDP reports a range
  (`date_start` to `date_end`) whose width `date_prec` sets.
- **No null geometry in this release.** Every one of 2,418 rows has a
  latitude and longitude.
- **A whole-dataset refresh, not an append.** Each monthly Candidate file
  is UCDP's current full snapshot for the period it covers, not a delta.
  A rebuild of this collection replaces its Parquet; it does not merge the
  new file with the old one.

## What this must not be used for

Do not use this collection to target anything or anyone. It records
reported conflict events with fatality counts, most of them still under
UCDP's own review. Positions are as UCDP coded them from public
reporting; this catalog has not verified any position, death count or
attribution. A `country`-precision row is a country centroid, not a
located incident: do not treat it as one.

## Licence

License: [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/).

See the group README for what each licence class means.

## Where to fix the data

Errors in the event coding or coordinates belong upstream, with UCDP,
through the contact route on [ucdp.uu.se](https://ucdp.uu.se). A
conversion error in this collection belongs in
[an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this repository.

## Further reading

- [UCDP GED Codebook, Version 26.1](https://ucdp.uu.se/downloads/ged/ged261.pdf) (the Candidate feed shares the GED schema)
- [UCDP downloads page](https://ucdp.uu.se/downloads/)
- Citation: Hegre, Håvard, Mihai Croicu, Kristine Eck, and Stina Högbladh (July 2020) Introducing the UCDP Candidate Events Dataset. Research & Politics. (exact text from the download page's cite box, read 2026-12-11)

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`ucdp-candidate.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/ucdp-candidate.parquet) | 0.4 MB |
| PMTiles | [`ucdp-candidate.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/ucdp-candidate.pmtiles) | 0.3 MB |

Row count: 2,418 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Recency | Colour by how long ago the event happened, from the oldest month in this release (pale) to the newest (dark). Computed from `event_date`. See AGENTS.md. This style separates few rows, and it is not the default for that reason. 2,389 of 2,418 rows in this release fall in the newest month, 98.8% of the total. UCDP revises a candidate month and moves it into the annual GED, so this provisional feed holds mostly the newest month. The release spans 2026-04-19 to 2026-10-31, and that span hides the spike. |
| Type of violence (default) | Colour by `type_of_violence_desc`: state-based conflict, non-state conflict or one-sided violence. The default, because it is the one reading that separates this release. The counts are state-based conflict 1,440, non-state conflict 715, one-sided violence 263. Recency does not separate it, because 98.8% of the rows fall in 1 month. |
| Fatalities | Colour and radius by `fatalities`, square-root scaled, the same ramp `ucdp-ged` uses. |
| Location precision | Colour by `geo_precision`. Gray marks a `country` row or a NULL row (where_prec 5 or 7): neither is a located point. |
| Region | Colour by UCDP's own `region`. |

## Source and license

Producer: [Uppsala Conflict Data Program (UCDP), Uppsala University](https://ucdp.uu.se/).
Original source: [UCDP Candidate Events Dataset 26.0.x (monthly)](https://ucdp.uu.se/downloads/).
Original files:

- [Candidate 26.0.10 CSV](https://ucdp.uu.se/downloads/candidateged/GEDEvent_v26_0_10.csv)

Mirrored release: **26.0.10, monthly**.

License: [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/). 

Attribution: *Source: Uppsala Conflict Data Program (UCDP), Department of Peace and Conflict Research, Uppsala University, ucdp.uu.se*

Cite as: *Hegre, Håvard, Mihai Croicu, Kristine Eck, and Stina Högbladh (July 2020) Introducing the UCDP Candidate Events Dataset. Research & Politics. (exact text from the download page's cite box, read 2026-12-11)*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

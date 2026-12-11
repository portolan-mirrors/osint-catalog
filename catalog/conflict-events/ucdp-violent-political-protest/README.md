# UCDP Violent Political Protest (VPP) GED

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-violent-political-protest/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/).

## What a row is

One row per event in the UCDP Violent Political Protest (VPP) GED, UCDP's 4th, separately-defined category of organized violence (type_of_violence 4): a contested incompatibility over government or territory where armed force used in civil protest, between a state government and an informally organized protest group, kills at least 25 people in a calendar year, 2011 to 2025. Mutually exclusive with the state-based, non-state and one-sided categories ucdp-ged and ucdp-candidate carry. This is a separate UCDP product from `ucdp-ged`
and `ucdp-candidate`: its events are mutually exclusive with those 2
collections' state-based, non-state and one-sided categories. UCDP's
downloads page now cites GED and VPP together ("Organized violence
1989-2025, and violent political protests," *Journal of Peace Research*,
2026), so a future annual GED release may fold `type_of_violence` 4 rows
into [conflict-events/ucdp-ged](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/collection.json) directly; as of this
mirror (GED 26.1, VPP 26.1.4) it has not, and every row of this collection
still comes from VPP's own, separate CSV.

## Coverage

| Measure | Value |
|---|---|
| Events | 1,429 |
| With a position | 1,429 |
| Countries | 31 |
| UCDP conflicts | 39 |
| Date range | 2011-01-01 to 2025-12-31 |
| Total fatalities (`best`, summed) | 8,485 |

Countries with the most events: Israel (ISR, 348), Egypt (EGY, 162), Iran (IRN, 150), Iraq (IRQ, 115), India (IND, 85), Venezuela (VEN, 61), Myanmar (Burma) (MMR, 55), Bangladesh (BGD, 49).

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## What "violent political protest" means

UCDP's VPP Dataset Codebook v.20.1 defines a violent political protest as
"a contested incompatibility that concerns government and/or territory
where the use of armed force in civil protest between two parties, of
which one is the government of a state and the other an informally
organized protest group, results in at least 25 deaths in one calendar
year." Civil protest is "a manifestation of active opposition that is
non-military organized, including demonstrations, riots, boycotts,
sit-ins, strikes, looting etc." VPP cases are mutually exclusive with
UCDP's state-based, non-state and one-sided categories: the protesting
side is not a formally organized armed actor (ruling out state-based or
non-state conflict), and it is armed rather than purely a target (ruling
out one-sided violence). Every row in this collection carries
`type_of_violence` 4 and `type_of_violence_desc` quotes this definition in
full; see [https://ucdp.uu.se/downloads/vpp/vpp_codebook_v20_1.pdf](https://ucdp.uu.se/downloads/vpp/vpp_codebook_v20_1.pdf) for the complete
codebook.

## geo_precision: mapped from UCDP's where_prec

AGENTS.md "The shared event core" normalizes every conflict-events
collection's location precision to one of `exact`, `locality`, `adm2`,
`adm1`, `country`. UCDP's own `where_prec` has seven codes
([GED Codebook v26.1](https://ucdp.uu.se/downloads/ged/ged261.pdf), where_prec field definition and
section 5.4.2), the identical mapping `ucdp-ged` and `ucdp-candidate` use,
with UCDP's own wording for each code kept verbatim in `where_prec_desc`:

| UCDP `where_prec` | This catalog's `geo_precision` | Rows in this release |
|---|---|---|
| 1 | exact | 1,068 (74.7%) |
| 2 | locality | 172 (12.0%) |
| 3 | adm2 | 34 (2.4%) |
| 4 | adm1 | 59 (4.1%) |
| 5 | NULL (linear feature or fuzzy polygon) | 27 (1.9%) |
| 6 | country | 69 (4.8%) |

Codes 5 and 7 become NULL rather than a guess; this release has no code-7
(at-sea or in-the-air) row. A `country`-precision row (`where_prec` 6) is
UCDP's own country centroid. This catalog does not geocode it any more
precisely than UCDP did.

## Quirks

- **`type_of_violence` is always 4 here.** Every row in this collection is
  a violent political protest; `ucdp-ged` and `ucdp-candidate` never carry
  code 4 in this mirror (verified against both built files). A future
  annual GED release may change that; this collection would then need a
  reconciliation pass, not an automatic one.
- **`best` is the sum of its parts.** `best` = `deaths_a` + `deaths_b` +
  `deaths_civilians` + `deaths_unknown`, always. `fatalities` copies
  `best`. `high` and `low` are UCDP's reliability bounds around it.
- **`country` is not an ISO name.** UCDP uses Gleditsch-and-Ward-style
  names and keeps some historical names in parentheses, e.g.
  `DR Congo (Zaire)`, `Myanmar (Burma)`. `iso3` is this catalog's hand-built
  mapping; see `tools/collections/ucdp_common.py` `ISO3_BY_COUNTRY`. This
  release's 31 countries include 1 (Kazakhstan) that neither `ucdp-ged` nor
  `ucdp-candidate` needed; it was added to that shared mapping for this
  build.
- **`source_url` is always NULL.** UCDP cites a source by name, publishing
  office and date, never by URL.
- **`event_date` is `date_start`, not a midpoint.** UCDP reports a range
  (`date_start` to `date_end`) whose width `date_prec` sets.
- **No null geometry in this release.** Every one of 1,429 rows has a
  latitude and longitude.
- **A fixed release, not a monthly feed.** Unlike `ucdp-candidate`, VPP
  26.1.4 is not published on a monthly cadence on UCDP's downloads page;
  rebuilding this collection re-downloads the same URL and gets the same
  file until UCDP publishes a new VPP version.

## What this must not be used for

Do not use this collection to target anything or anyone. It records
reported violent-protest events with fatality counts. Positions are as
UCDP coded them from public reporting; this catalog has not verified any
position, death count or attribution. A `country`-precision row is a
country centroid, not a located incident: do not treat it as one.

## Licence

License: [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/).

See the group README for what each licence class means.

## Where to fix the data

Errors in the event coding or coordinates belong upstream, with UCDP,
through the contact route on [ucdp.uu.se](https://ucdp.uu.se). A
conversion error in this collection belongs in
[an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this repository.

## Further reading

- [UCDP VPP Dataset Codebook, Version 20.1](https://ucdp.uu.se/downloads/vpp/vpp_codebook_v20_1.pdf)
- [UCDP GED Codebook, Version 26.1](https://ucdp.uu.se/downloads/ged/ged261.pdf) (VPP shares the GED schema)
- [UCDP downloads page](https://ucdp.uu.se/downloads/)
- Citation: Svensson, Isak, Susanne Schaftenaar & Marie Allansson (2022). Violent Political Protest: Introducing a New Uppsala Conflict Data Program Data Set on Organized Violence, 1989-2019. Journal of Conflict Resolution. https://doi.org/10.1177/00220027221109791 (exact text from the download page's cite box, read 2026-12-11)

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`ucdp-violent-political-protest.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-violent-political-protest/ucdp-violent-political-protest.parquet) | 0.2 MB |
| PMTiles | [`ucdp-violent-political-protest.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-violent-political-protest/ucdp-violent-political-protest.pmtiles) | 0.2 MB |

Row count: 1,429 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Fatalities (default) | Colour and radius by `fatalities` (UCDP's `best` estimate), square-root scaled. The default, because fatalities is the first question a reader asks of a conflict-events collection. |
| Location precision | Colour by `geo_precision`. Gray marks a `country` row, UCDP's own country centroid, and also marks a NULL row (where_prec 5: a linear feature or fuzzy polygon): neither is a located point, so neither gets a ramp colour. |
| Year | Colour by `year`, 2011 to 2025. |
| Region | Colour by UCDP's own `region`. |
| Top 10 conflicts | Colour by `conflict_name`, the 10 largest of the 39 VPP conflicts in this release by row count. Every other conflict falls back to gray. |

## Source and license

Producer: [Uppsala Conflict Data Program (UCDP), Uppsala University](https://ucdp.uu.se/).
Original source: [UCDP Violent Political Protest GED](https://ucdp.uu.se/downloads/).
Original files:

- [VPP 26.1.4 CSV](https://ucdp.uu.se/downloads/vpp/GEDEvent_v26_1_4_1101_2512.csv)

Mirrored release: **26.1.4 (2011-2025)**.

License: [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/). 

Attribution: *Source: Uppsala Conflict Data Program (UCDP), Department of Peace and Conflict Research, Uppsala University, ucdp.uu.se*

Cite as: *Svensson, Isak, Susanne Schaftenaar & Marie Allansson (2022). Violent Political Protest: Introducing a New Uppsala Conflict Data Program Data Set on Organized Violence, 1989-2019. Journal of Conflict Resolution. https://doi.org/10.1177/00220027221109791 (exact text from the download page's cite box, read 2026-12-11)*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

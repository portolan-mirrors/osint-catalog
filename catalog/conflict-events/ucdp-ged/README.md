# UCDP Georeferenced Event Dataset (GED)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/).

## What a row is

One row per organized-violence event in the UCDP Georeferenced Event Dataset (GED), UCDP's own curated, annually released archive of state-based conflict, non-state conflict and one-sided violence events with a geocoded location, 1989 to 2025. This is UCDP's annual release: preliminary monthly
events are in [conflict-events/ucdp-candidate](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/collection.json)
until the next annual GED folds them in here.

## Coverage

| Measure | Value |
|---|---|
| Events | 417,968 |
| With a position | 417,968 |
| Countries | 126 |
| UCDP conflicts | 1,581 |
| Date range | 1989-01-01 to 2025-12-31 |
| Total fatalities (`best`, summed) | 4,257,891 |

By type of violence: state-based 292,121, non-state 61,451, one-sided 64,396.

Countries with the most events: Syria (SYR, 88,289), Afghanistan (AFG, 42,476), Ukraine (UKR, 40,434), Mexico (MEX, 25,714), India (IND, 18,209), Colombia (COL, 16,481), Israel (ISR, 11,554), DR Congo (Zaire) (COD, 10,078).

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## geo_precision: mapped from UCDP's where_prec

AGENTS.md "The shared event core" normalizes every conflict-events
collection's location precision to one of `exact`, `locality`, `adm2`,
`adm1`, `country`. UCDP's own `where_prec` has seven codes
([GED Codebook v26.1](https://ucdp.uu.se/downloads/ged/ged261.pdf), where_prec field definition and
section 5.4.2). The mapping, with UCDP's own wording for each code kept
verbatim in `where_prec_desc`:

| UCDP `where_prec` | This catalog's `geo_precision` | Rows in this release |
|---|---|---|
| 1 | exact | 194,544 (46.5%) |
| 2 | locality | 101,236 (24.2%) |
| 3 | adm2 | 59,437 (14.2%) |
| 4 | adm1 | 38,531 (9.2%) |
| 5 | NULL (linear feature or fuzzy polygon) | 18,645 (4.5%) |
| 6 | country | 5,309 (1.3%) |
| 7 | NULL (at sea or in the air) | 266 (0.1%) |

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

- **`best` is the sum of its parts.** `best` = `deaths_a` + `deaths_b` +
  `deaths_civilians` + `deaths_unknown`, always. `fatalities` copies `best`.
  `high` and `low` are UCDP's reliability bounds around it.
- **`country` is not an ISO name.** UCDP uses Gleditsch-and-Ward-style
  names and keeps some historical names in parentheses, e.g.
  `DR Congo (Zaire)`, `Myanmar (Burma)`, `Russia (Soviet Union)`. `iso3` is
  this catalog's hand-built mapping from the exact country strings in this
  release to ISO 3166-1 alpha-3; see `tools/collections/ucdp_common.py`
  `ISO3_BY_COUNTRY`.
- **`source_url` is always NULL.** UCDP cites a source by name, publishing
  office and date (`source_article`, `source_office`, `source_date`), never
  by URL.
- **`event_date` is `date_start`, not a midpoint.** UCDP reports a range
  (`date_start` to `date_end`) whose width `date_prec` sets; a row with
  `date_prec` 5 can span up to a year. Use `date_end` directly for the
  range's far side.
- **No null geometry in this release.** Every one of 417,968 rows has a
  latitude and longitude, so `with_geom` equals the row count. A future
  UCDP release could still carry an unlocated row; this catalog keeps a
  row with no coordinate rather than dropping it, per AGENTS.md.

## What this must not be used for

Do not use this collection to target anything or anyone. It records
reported conflict events with fatality counts. Positions are as UCDP
coded them from public reporting; this catalog has not verified any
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

- [UCDP GED Codebook, Version 26.1](https://ucdp.uu.se/downloads/ged/ged261.pdf)
- [UCDP downloads page](https://ucdp.uu.se/downloads/)
- Citation: Shawn Davies, Thérése Pettersson, Magnus Öberg, Organized violence 1989–2025, and violent political protests, Journal of Peace Research, 2026. https://doi.org/10.1093/jopres/xjag046; and Sundberg, Ralph and Erik Melander (2013) Introducing the UCDP Georeferenced Event Dataset. Journal of Peace Research 50(4). (exact text from the download page's cite box, read 2026-12-11)

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`ucdp-ged.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.parquet) | 37.0 MB |
| PMTiles | [`ucdp-ged.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.pmtiles) | 16.0 MB |

Row count: 417,968 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Fatalities (default) | Colour and radius by `fatalities` (UCDP's `best` estimate), square-root scaled: the range runs from 0 to 121,848, so a linear radius would be unreadable. The default, because fatalities is the first question a reader asks. |
| Type of violence | Colour by `type_of_violence_desc`: state-based conflict, non-state conflict or one-sided violence. UCDP's full definition of each is in the column description. |
| Location precision | Colour by `geo_precision`. Gray marks a `country` row, UCDP's own country centroid, and also marks a NULL row (where_prec 5 or 7, a linear feature or an at-sea position): neither is a located point, so neither gets a ramp colour. |
| Year | Colour by `year`, in decade-scale bands. |
| Region | Colour by UCDP's own `region`. |
| Civilian deaths | Colour by `deaths_civilians`. Red, like fatalities: this catalog's palette reserves red for fatalities and destruction only. |

## Source and license

Producer: [Uppsala Conflict Data Program (UCDP), Uppsala University](https://ucdp.uu.se/).
Original source: [UCDP Georeferenced Event Dataset (GED) Global 26.1](https://ucdp.uu.se/downloads/).
Original files:

- [GED 26.1 CSV](https://ucdp.uu.se/downloads/ged/ged261-csv.zip)

Mirrored release: **26.1 (1989-2025)**.

License: [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/). 'All datasets are free of charge and licensed under CC BY 4.0 — you are free to use and redistribute them provided you cite the relevant publications listed with each dataset.' (https://ucdp.uu.se/downloads/, read and HTTP-verified 2026-12-11). ged261-csv.zip resolves (200, `39,122,522` bytes, last-modified 2026-06-08), confirming 26.1 is still the current GED release. (UCDP's own published file size, checked 2026-12-11; not a count of this catalog's own data.)

Attribution: *Source: Uppsala Conflict Data Program (UCDP), Department of Peace and Conflict Research, Uppsala University, ucdp.uu.se*

Cite as: *Shawn Davies, Thérése Pettersson, Magnus Öberg, Organized violence 1989–2025, and violent political protests, Journal of Peace Research, 2026. https://doi.org/10.1093/jopres/xjag046; and Sundberg, Ralph and Erik Melander (2013) Introducing the UCDP Georeferenced Event Dataset. Journal of Peace Research 50(4). (exact text from the download page's cite box, read 2026-12-11)*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

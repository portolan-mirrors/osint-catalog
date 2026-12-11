# UK Sanctions List: ships

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/uk-sanctions-list/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

## What a row is

One row per ship on the UK Sanctions List with `Designation Type = Ship`.
The source CSV lists one row per name (a primary name plus one row per
alias) for every designated individual, entity and ship; this builder
keeps only the ship rows and collapses each ship's alias rows into one
row, with its other names kept in `aliases`.

## Coverage

| Measure | Value |
|---|---|
| Ships | 694 |
| With an IMO number | 693 |
| Distinct IMOs | 693 |
| Sanctions regimes | 3 |
| Also in `gur-vessels` (by IMO) | 653 of 1487 gur-vessels IMOs |

Regimes with the most designated ships: The Russia (Sanctions) (EU Exit) Regulations 2019 (655), The Democratic People's Republic of Korea (Sanctions) (EU Exit) Regulations 2019 (37), The Libya (Sanctions) (EU Exit) Regulations 2020 (2).

Flags with the most designated ships: Panama (127), Russia (118), Gabon (51), Barbados (46), Comoros (38), Sierra Leone (29), North Korea (20), Palau (20).

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **The IMO field is not a bare number.** Most values are `IMO` directly
  followed by 7 digits with no space (`IMO9562233`); a smaller group are
  a bare 7-digit number with no prefix at all. One ship on the live file
  (checked 2026-12-11) carries no IMO number at all and keeps a NULL
  `imo`.
- **The source file carries exact-duplicate rows.** 652 rows across the
  whole UK Sanctions List CSV, including some ship rows, are byte-for-byte
  identical to another row. The builder de-duplicates before grouping.
- **`sanctions_imposed` can repeat itself.** Some ships carry the same
  sanction description twice, pipe-separated, in the source's own field
  (`Shipping sanctions: ... | Shipping sanctions: ...`). That is kept as
  published, not collapsed.
- **`tonnage`, `length_m` and `year_built` are the one clean numeric
  group.** Every value for these three fields in the live file is plain
  digits; no comma thousands separators like OFAC's tonnage fields.
- **`name` is sometimes the IMO number, not a ship name.** 12 ships on
  the live file (checked 2026-12-11) carry a `Primary name` row whose
  `Name 6` text is literally `IMO <number>`. When that happens the ship's
  actual name, if the source lists one, is only in `aliases`.

## What this must not be used for

Do not use this collection to target anything or anyone. It records a
sanctions designation published by a UK government department. This
catalog has not verified any flag, owner or statement of reasons against
any other source.

## Licence

License: [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

## Where to fix the data

Errors belong upstream, with the FCDO, through the contact route on
[the UK Sanctions List guidance page](https://www.gov.uk/government/publications/the-uk-sanctions-list). A conversion error in this collection belongs in [an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this repository.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`uk-sanctions-list.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/uk-sanctions-list/uk-sanctions-list.parquet) | 0.1 MB |

Row count: 694 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Source and license

Producer: [UK Foreign, Commonwealth & Development Office](https://www.gov.uk/government/organisations/foreign-commonwealth-development-office).
Original source: [UK Sanctions List (FCDO): designated ships and entities](https://www.gov.uk/government/publications/the-uk-sanctions-list).
Original files:

- [UK Sanctions List CSV](https://sanctionslist.fcdo.gov.uk/docs/UK-Sanctions-List.csv)
- [UK Sanctions List XML](https://sanctionslist.fcdo.gov.uk/docs/UK-Sanctions-List.xml)
- [UK Sanctions List ODS](https://sanctionslist.fcdo.gov.uk/docs/UK-Sanctions-List.ods)

Mirrored release: **see collection.json `updated`**.

License: [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Confirmed 2026-12-11 on https://www.gov.uk/government/publications/the-uk-sanctions-list: 'All content is available under the Open Government Licence v3.0, except where otherwise stated', with '© Crown copyright'. The OFSI Consolidated List of Asset Freeze Targets closed 2026-01-28 and is no longer updated; its old CSV endpoint now 404s. The UK Sanctions List is the sole current source, per the same page: 'The UK Sanctions List is now the only source for all UK sanctions designations.'

Attribution: *Source: UK Foreign, Commonwealth & Development Office (FCDO), UK Sanctions List. Contains public sector information licensed under the Open Government Licence v3.0.*

Cite as: *UK Sanctions List (FCDO): designated ships and entities.*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

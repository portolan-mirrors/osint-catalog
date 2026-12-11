# OFAC SDN list: vessels and aircraft

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [US Government work (17 U.S.C. 105)](https://www.usa.gov/government-copyright).

## What a row is

One row per vessel or aircraft `Profile` on the OFAC SDN list's Advanced
XML export. A `Profile` with `PartySubTypeID="1"` is a vessel; `"2"` is
an aircraft. Every other party type (person, entity, vessel's own owner
company as a separate listing) is out of scope for this collection.

## Coverage

| Measure | Value |
|---|---|
| Rows | 1906 |
| Vessels | 1564 |
| Aircraft | 342 |
| With an IMO number | 1551 |
| Distinct IMOs | 1551 |
| Also in `gur-vessels` (by IMO) | 687 of 1487 gur-vessels IMOs |

Flags with the most listed vessels: Panama (274), Russia (243), Iran (192), China (158), Democratic People's Republic of Korea (73), Barbados (72), Liberia (58), Palau (51).

Sanctions programs with the most listed vessels and aircraft: RUSSIA-EO14024 (534), IRAN-EO13902 (347), IRAN (254), IFSR (227), SDGT (217), NPWMD (191), UKRAINE-EO13662 (182), GLOMAG (157).

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **One collection, two kinds of row.** `subtype` says whether a row is a
  vessel or an aircraft. Most columns apply to one kind only and are NULL
  on the other (`flag` and `tonnage` for a vessel; `tail_number` and
  `model` for an aircraft).
- **The IMO field is not perfectly clean.** OFAC's own registration-number
  text is usually `IMO 9013701`, but a few rows in the live file carry a
  double space (`IMO  8730455`), and three carry a value that is not an
  IMO at all (`RS 130280`, `15411`). Those three keep a NULL `imo` rather
  than a guessed value.
- **No per-entity source page.** OFAC's bulk exports carry no URL per
  listing. There is no `source_url` column here, unlike the GUR
  collections, because OFAC gives no equivalent deep link to point one at.
- **`tonnage` and `tonnage_gross` stay text.** Some values carry comma
  thousands separators (`298,732`) as OFAC publishes them; this column
  is not cast to a number.
- **Aircraft tail number can be the party's own name, not a `Feature`.**
  Several aircraft rows carry no `tail_number` value (FeatureTypeID 64)
  because OFAC lists the tail number itself as the party's primary name
  instead (for example `EP-GOL`). Check `name` when `tail_number` is
  NULL on an aircraft row.
- **`manufacture_date` can be a range.** OFAC's own date fields are
  sometimes year-only; this catalog keeps the full `Start..End` range
  OFAC publishes (`1991-01-01 to 1991-12-31`) rather than picking one day.

## What this must not be used for

Do not use this collection to target anything or anyone. It records a
sanctions designation published by a federal agency. This catalog has
not verified any flag, owner, operator or program value against any
other source.

## Licence

License: [US Government work (17 U.S.C. 105)](https://www.usa.gov/government-copyright).

## Where to fix the data

Errors belong upstream, with OFAC: https://ofac.treasury.gov/contact-ofac.
A conversion error in this collection belongs in
[an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this repository.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`ofac-sdn-vessels-aircraft.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/ofac-sdn-vessels-aircraft.parquet) | 0.1 MB |

Row count: 1,906 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Source and license

Producer: [U.S. Department of the Treasury, Office of Foreign Assets Control](https://ofac.treasury.gov/).
Original source: [OFAC SDN and Consolidated lists: vessels and aircraft](https://sanctionslist.ofac.treas.gov/).
Original files:

- [SDN advanced XML (canonical, about 53 MB, carries the vessel and aircraft features)](https://www.treasury.gov/ofac/downloads/sanctions/1.0/sdn_advanced.xml)
- [SDN CSV (flat, no vessel feature detail)](https://www.treasury.gov/ofac/downloads/sdn.csv)
- [SDN XML (legacy schema)](https://www.treasury.gov/ofac/downloads/sdn.xml)
- [Consolidated non-SDN XML](https://www.treasury.gov/ofac/downloads/consolidated/consolidated.xml)

Mirrored release: **see collection.json `updated`**.

License: [US Government work (17 U.S.C. 105)](https://www.usa.gov/government-copyright). No OFAC- or Treasury-specific public-domain statement found. Checked https://home.treasury.gov/subfooter/site-policies-and-notices and OFAC FAQ pages on 2026-12-11; neither contains 'copyright' or 'public domain' text. The general federal rule applies instead: 'Government work is something created by a U.S. government officer or employee as part of their official duties' and is not copyrighted, but 'not everything that appears on a federal government website is a government work' (https://www.usa.gov/government-copyright, checked 2026-12-11). Publish as open on that general rule, not on an OFAC-specific grant.

Attribution: *Source: U.S. Department of the Treasury, Office of Foreign Assets Control (OFAC), Specially Designated Nationals and Blocked Persons (SDN) List*

Cite as: *OFAC SDN and Consolidated lists: vessels and aircraft.*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

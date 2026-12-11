# GUR shadow fleet: ship masters

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-masters/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

**No license is granted.** All rights remain with Defence Intelligence of Ukraine (GUR), War & Sanctions portal. This catalog publishes the data for research, journalism and sanctions-compliance use, with the producer's attribution. The producer publishes no license and no terms of use for this data. See the producer's own page: https://war-sanctions.gur.gov.ua. Takedown on request: [open an issue](https://github.com/portolan-mirrors/osint-catalog/issues).

## What a row is

One row per ship master GUR names on its captains listing, linked to the vessel GUR says that master commands.

## Coverage

| Measure | Value |
|---|---|
| Masters | 545 |
| Distinct citizenships | 15 |
| With a matched vessel link | 545 (100.0%) |
| Distinct vessels commanded | 455 |

Citizenships with the most masters: russian federation (328), India (91), People's Republic of China (70), Philippines (16), Vietnam (13), Pakistan (5), Myanmar (4), Syria (4).

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **`dob` and `tin` are not in this table, and never will be.** GUR's
  captains listing publishes a master's date and place of birth and a tax
  identification number alongside the fields this catalog keeps.
  `docs/HANDOFF.md` decision 2 and `AGENTS.md` "Personal data and safety"
  require dropping both: a sanctions designation needs the name,
  citizenship and vessel link, not a birth date or a tax id.
  `gur_common.MASTER_DROP` removes both fields before a row reaches
  staging or the catalog.
- **`vessel_gur_id` is matched from a nearby link, not a structured
  field.** GUR's captains listing shows a master's card next to a link to
  the vessel's own page. A master whose card has no such link keeps a
  null `vessel_gur_id`.
- **Every row shares one `source_url`.** GUR gives masters no individual
  detail page: every row's `source_url` is the one captains listing page.
- **There is no date column.** GUR does not say when a master was
  recorded as commanding a vessel.

## What this must not be used for

Do not use this collection to target, locate or harass any person. It
names living people linked to a vessel-sanctions designation that
Ukraine's state intelligence service publishes. This catalog has not
verified any name, citizenship or vessel link against an independent
source. Positions in `gur-vessels` and `gur-port-visits` are the vessel's
recorded port calls, not a person's location.

## Licence

**No license is granted.** All rights remain with Defence Intelligence of Ukraine (GUR), War & Sanctions portal. This catalog publishes the data for research, journalism and sanctions-compliance use, with the producer's attribution. The producer publishes no license and no terms of use for this data. See the producer's own page: https://war-sanctions.gur.gov.ua. Takedown on request: [open an issue](https://github.com/portolan-mirrors/osint-catalog/issues).

See [RIGHTS](https://github.com/portolan-mirrors/osint-catalog/blob/main/docs/research/gur-v0.1-metadata/RIGHTS.md)
for the full statement, and the group README for what each licence class
means.

## Where to fix the data

Errors belong upstream, with GUR, through the contact route on
[war-sanctions.gur.gov.ua](https://war-sanctions.gur.gov.ua). A conversion
error in this collection belongs in
[an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this repository.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`gur-masters.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-masters/gur-masters.parquet) | 0.0 MB |

Row count: 545 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Source and license

Producer: [Defence Intelligence of Ukraine (GUR), War & Sanctions portal](https://war-sanctions.gur.gov.ua).
Original source: [GUR War & Sanctions: ship masters (dob and tin dropped)](https://war-sanctions.gur.gov.ua).

Mirrored release: **see collection.json `updated`**.

The producer publishes no license and no terms of use for this data. See the producer's own page: https://war-sanctions.gur.gov.ua. No license, terms-of-use or copyright statement found anywhere on https://war-sanctions.gur.gov.ua: checked the homepage (/en) and the Rostec section footer on 2026-12-11; both footers show only navigation and social links, no legal text. Maintainer decision 2026-12-11: publish rights-reserved with attribution, research-use notice and a takedown contact. Best available takedown contact: war-sanctions@gur.gov.ua, reported by statewatch.org.ua covering the portal's 2026 relaunch (https://statewatch.org.ua/en/publications/novyny/sanktsii/hur-perezapustylo-portal-viyna-i-sanktsii); not itself seen on a GUR-owned page, so treat as researched, not attested, until confirmed directly on the site.

Attribution: *Source: Defence Intelligence of Ukraine (GUR), War & Sanctions portal, war-sanctions.gur.gov.ua*

Cite as: *GUR War & Sanctions: ship masters (dob and tin dropped).*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

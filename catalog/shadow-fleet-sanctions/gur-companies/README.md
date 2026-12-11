# GUR shadow fleet: owners, managers and operators

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-companies/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

**No license is granted.** All rights remain with Defence Intelligence of Ukraine (GUR), War & Sanctions portal. This catalog publishes the data for research, journalism and sanctions-compliance use, with the producer's attribution. The producer publishes no license and no terms of use for this data. See the producer's own page: https://war-sanctions.gur.gov.ua. Takedown on request: [open an issue](https://github.com/portolan-mirrors/osint-catalog/issues).

## What a row is

One row per company that GUR names as a ship owner, commercial manager or safety manager of a shadow-fleet vessel.

## Coverage

| Measure | Value |
|---|---|
| Companies | 1529 |
| Countries | 51 |
| With an owner role | 1042 |
| With a commercial-manager role | 848 |
| With a safety-manager role | 557 |
| Vessels per company | 1 to 28, mean 1.6 |

Countries with the most companies: Hong Kong (296), russian federation (292), Marshall Islands (180), United Arab Emirates (135), Seychelles (87), Liberia (86), India (73), Turkey (64).

Companies linked to the most vessels:

| Company | Country | Vessels |
|---|---|---|
| OJSC "Northern Shipping Company" | russian federation | 28 |
| Mg-flot LLC | russian federation | 26 |
| Scf Tm Ltd | russian federation | 26 |
| Pola Rise LLC | russian federation | 20 |
| Tk Nord Project LLC | russian federation | 15 |

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **The table is derived.** GUR publishes no standalone companies list.
  The builder reads every vessel detail page and collects the owner,
  commercial-manager and safety-manager blocks from it. A company that no
  vessel's page names does not appear.
- **No geometry.** GUR gives a company's country, not a position. This
  collection carries no map and no `geometry` column. Join to
  `gur-vessels` and style the vessel's own position instead.
- **`vessel_count` counts listed vessels, not role assignments.** A
  company with one role on three vessels and a second role on two of the
  same three vessels still counts three.
- **A company can hold more than one role.** `roles` is a JSON array, and
  `owners` plus `commercial` plus `safety` in the Coverage table can
  exceed the row count.

## What this must not be used for

Do not use this collection to target anything or anyone. It records a
sanctions designation published by a state intelligence service. This
catalog has not verified any company name, country, role or vessel link.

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
| GeoParquet | [`gur-companies.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-companies/gur-companies.parquet) | 0.0 MB |

Row count: 1,529 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Source and license

Producer: [Defence Intelligence of Ukraine (GUR), War & Sanctions portal](https://war-sanctions.gur.gov.ua).
Original source: [GUR War & Sanctions: owners, managers and operators](https://war-sanctions.gur.gov.ua).

Mirrored release: **see collection.json `updated`**.

The producer publishes no license and no terms of use for this data. See the producer's own page: https://war-sanctions.gur.gov.ua. No license, terms-of-use or copyright statement found anywhere on https://war-sanctions.gur.gov.ua: checked the homepage (/en) and the Rostec section footer on 2026-12-11; both footers show only navigation and social links, no legal text. Maintainer decision 2026-12-11: publish rights-reserved with attribution, research-use notice and a takedown contact. Best available takedown contact: war-sanctions@gur.gov.ua, reported by statewatch.org.ua covering the portal's 2026 relaunch (https://statewatch.org.ua/en/publications/novyny/sanktsii/hur-perezapustylo-portal-viyna-i-sanktsii); not itself seen on a GUR-owned page, so treat as researched, not attested, until confirmed directly on the site.

Attribution: *Source: Defence Intelligence of Ukraine (GUR), War & Sanctions portal, war-sanctions.gur.gov.ua*

Cite as: *GUR War & Sanctions: owners, managers and operators.*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

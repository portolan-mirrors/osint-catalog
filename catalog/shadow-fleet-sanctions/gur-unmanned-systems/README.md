# GUR: Russian UAV manufacturers

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-unmanned-systems/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

**No license is granted.** All rights remain with Defence Intelligence of Ukraine (GUR), War & Sanctions portal. This catalog publishes the data for research, journalism and sanctions-compliance use, with the producer's attribution. The producer publishes no license and no terms of use for this data. See the producer's own page: https://war-sanctions.gur.gov.ua/en/uav/companies. Takedown on request: [open an issue](https://github.com/portolan-mirrors/osint-catalog/issues).

## What a row is

One row per Russian legal entity GUR names as a manufacturer of unmanned systems (UAVs).

## Coverage

| Measure | Value |
|---|---|
| Entities | 179 |
| Distinct UAV products named | 239 |
| With a sanctions list of their own | 134 |
| Distinct TINs | 177 |

Sanctioning jurisdictions named most often, among rows that carry one: Ukraine (119), EU (102), Switzerland (83), USA (81), Canada (47), Japan (42), New Zealand (20), Australia (18).

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **A product can belong to more than one entity.** GUR lists a UAV
  product under every manufacturer, supplier or developer it names for
  that product, so counting rows by product over-counts entities, and
  counting products by entity over-counts products. `distinct_products`
  above is the distinct UAV product count across every row.
- **Most rows carry no sanctions list.** GUR's basis for listing an entity
  here is being a named UAV manufacturer, not a jurisdiction-by-
  jurisdiction sanctions designation.
- **No detail page is fetched.** Every field here is already on GUR's
  listing-page card; this collection only paginates
  https://war-sanctions.gur.gov.ua/en/uav/companies.
- **No geometry.** GUR gives a product list and sometimes a sanctions
  list, not a position.

## What this must not be used for

Do not use this collection to target anything or anyone. It records a
designation published by a state intelligence service. This catalog has
not verified any entity name, product name or TIN against an independent
source.

## Licence

**No license is granted.** All rights remain with Defence Intelligence of Ukraine (GUR), War & Sanctions portal. This catalog publishes the data for research, journalism and sanctions-compliance use, with the producer's attribution. The producer publishes no license and no terms of use for this data. See the producer's own page: https://war-sanctions.gur.gov.ua/en/uav/companies. Takedown on request: [open an issue](https://github.com/portolan-mirrors/osint-catalog/issues).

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
| GeoParquet | [`gur-unmanned-systems.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-unmanned-systems/gur-unmanned-systems.parquet) | 0.0 MB |

Row count: 179 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Source and license

Producer: [Defence Intelligence of Ukraine (GUR), War & Sanctions portal](https://war-sanctions.gur.gov.ua).
Original source: [GUR War & Sanctions: Russian UAV-manufacturer enterprises (lead)](https://war-sanctions.gur.gov.ua/en/uav/companies).

Mirrored release: **see collection.json `updated`**.

The producer publishes no license and no terms of use for this data. See the producer's own page: https://war-sanctions.gur.gov.ua/en/uav/companies. No license, terms-of-use or copyright statement found anywhere on https://war-sanctions.gur.gov.ua: checked the homepage (/en) and the Rostec section footer on 2026-12-11; both footers show only navigation and social links, no legal text. Maintainer decision 2026-12-11: publish rights-reserved with attribution, research-use notice and a takedown contact. Best available takedown contact: war-sanctions@gur.gov.ua, reported by statewatch.org.ua covering the portal's 2026 relaunch (https://statewatch.org.ua/en/publications/novyny/sanktsii/hur-perezapustylo-portal-viyna-i-sanktsii); not itself seen on a GUR-owned page, so treat as researched, not attested, until confirmed directly on the site.

Attribution: *Source: Defence Intelligence of Ukraine (GUR), War & Sanctions portal, war-sanctions.gur.gov.ua*

Cite as: *GUR War & Sanctions: Russian UAV-manufacturer enterprises (lead).*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

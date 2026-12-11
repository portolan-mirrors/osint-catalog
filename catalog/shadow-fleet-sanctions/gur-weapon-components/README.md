# GUR: enterprises supplying foreign weapon components

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-weapon-components/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

**No license is granted.** All rights remain with Defence Intelligence of Ukraine (GUR), War & Sanctions portal. This catalog publishes the data for research, journalism and sanctions-compliance use, with the producer's attribution. The producer publishes no license and no terms of use for this data. See the producer's own page: https://war-sanctions.gur.gov.ua. Takedown on request: [open an issue](https://github.com/portolan-mirrors/osint-catalog/issues).

## What a row is

One row per legal entity GUR names as supplying a foreign-made component found in a Russian weapon.

**This collection mirrors only GUR's enterprise-centred listing**,
https://war-sanctions.gur.gov.ua/en/components/companies. GUR also
publishes a weapon-centred view of the same lead at
https://war-sanctions.gur.gov.ua/en/components/weapon, one page per named
weapon or weapon family, each breaking that weapon down into individual
foreign-made parts and their manufacturers. Checked on 2026-12-11, those
pages use inconsistent, hand-assigned slugs with no shared id scheme (for
example `/en/page-molniya/components` next to
`/page-rassvet/companies?lang=en`), and at least one page documents
several distinct weapon variants together. Building a reliable,
one-row-per-component table from that view needs per-page handling this
build did not attempt; `weapons` below is the list of weapon names a
company's own card names, not a parsed breakdown of that second view.

## Coverage

| Measure | Value |
|---|---|
| Entities | 685 |
| With a registration number | 664 |
| With a TIN | 662 |
| Distinct weapon units named | 33 |
| With description text | 668 |

Weapon units named most often: Kh-59M2/M2A Missile (118); Su-57 multi-role fighter (103); Kh-101 Missile (94); 3M22 Zircon ballistic missile (79); Su-34 fighter-bomber (79); Su-35S multi-role fighter (79); Ballistic missile 9M723 "Iskander-M" (70); ORION UAV system (70).

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **Enterprise side only.** See the notice above. A reader who needs the
  weapon-by-weapon component breakdown must read GUR's own
  `/en/components/weapon` pages directly.
- **A weapon can link to many entities, and an entity to many weapons.**
  `weapons` is a JSON array; the Coverage table's weapon count is the
  distinct count across every row, not a per-row count.
- **`weapons` is split from one comma-joined GUR field**, not from
  separate list items the way `products` is in `gur-unmanned-systems`. A
  weapon name that itself contained ", " would split wrongly; none in the
  685 entities checked on 2026-12-11 does.
- **No detail page is fetched.** Every field here is already on GUR's
  listing-page card; this collection only paginates
  https://war-sanctions.gur.gov.ua/en/components/companies.
- **No geometry.** GUR gives a weapon-name list and a description, not a
  position.

## What this must not be used for

Do not use this collection to target anything or anyone. It records a
designation published by a state intelligence service. This catalog has
not verified any entity name, registration number or weapon link against
an independent source.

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
| GeoParquet | [`gur-weapon-components.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-weapon-components/gur-weapon-components.parquet) | 0.2 MB |

Row count: 685 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Source and license

Producer: [Defence Intelligence of Ukraine (GUR), War & Sanctions portal](https://war-sanctions.gur.gov.ua).
Original source: [GUR War & Sanctions: foreign components in Russian weapons (lead)](https://war-sanctions.gur.gov.ua).

Mirrored release: **see collection.json `updated`**.

The producer publishes no license and no terms of use for this data. See the producer's own page: https://war-sanctions.gur.gov.ua. No license, terms-of-use or copyright statement found anywhere on https://war-sanctions.gur.gov.ua: checked the homepage (/en) and the Rostec section footer on 2026-12-11; both footers show only navigation and social links, no legal text. Maintainer decision 2026-12-11: publish rights-reserved with attribution, research-use notice and a takedown contact. Best available takedown contact: war-sanctions@gur.gov.ua, reported by statewatch.org.ua covering the portal's 2026 relaunch (https://statewatch.org.ua/en/publications/novyny/sanktsii/hur-perezapustylo-portal-viyna-i-sanktsii); not itself seen on a GUR-owned page, so treat as researched, not attested, until confirmed directly on the site.

Attribution: *Source: Defence Intelligence of Ukraine (GUR), War & Sanctions portal, war-sanctions.gur.gov.ua*

Cite as: *GUR War & Sanctions: foreign components in Russian weapons (lead).*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

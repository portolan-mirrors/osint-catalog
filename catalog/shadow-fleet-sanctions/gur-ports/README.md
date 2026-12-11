# GUR shadow fleet: ports visited

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

**No license is granted.** All rights remain with Defence Intelligence of Ukraine (GUR), War & Sanctions portal. This catalog publishes the data for research, journalism and sanctions-compliance use, with the producer's attribution. The producer publishes no license and no terms of use for this data. See the producer's own page: https://war-sanctions.gur.gov.ua. Takedown on request: [open an issue](https://github.com/portolan-mirrors/osint-catalog/issues).

## What a row is

One row per port or terminal that at least one shadow-fleet vessel's GUR page lists among its visited ports.

## Coverage

| Measure | Value |
|---|---|
| Ports | 1286 |
| With a position | 1286 |
| In Russia | 126 (9.8%) |
| Countries | 125 |
| Listed vessels per port | 1 to 506, mean 16.3 |

Countries with the most ports: russia (126), PRC (121), Turkey (100), India (41), Brazil (35), Greece (35), USA (33), Iran (29).

Ports GUR connects to the most listed vessels:

| Port | Country | Listed vessels |
|---|---|---|
| Ust-Luga | russia | 506 |
| Primorsk | russia | 475 |
| Novorossiysk | russia | 446 |
| Port Said | Egypt | 415 |
| Suez | Egypt | 286 |

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **There is no date.** GUR's "Visited ports" block names ports with no
  date of call. A row says that GUR connects a vessel to a port. It does
  not say when, or how often, or in what order.
- **The table is derived.** GUR publishes no port list. The builder reads
  every vessel detail page and collects the ports from it. A port that no
  listed vessel visited does not appear.
- **`vessel_count` counts listed vessels, not calls.** It counts distinct
  vessel IMO numbers that GUR connects to the port.
- **A port with no coordinate is kept.** GUR's map data covers most ports
  but not all. A port with no position keeps a NULL geometry rather than
  being dropped.

## What this must not be used for

Do not use this collection to target anything or anyone. It records a
sanctions designation published by a state intelligence service. This
catalog has not verified any position, any vessel-port connection, or any
designation.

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
| GeoParquet | [`gur-ports.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/gur-ports.parquet) | 0.1 MB |
| PMTiles | [`gur-ports.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/gur-ports.pmtiles) | 0.3 MB |

Row count: 1,286 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Visits recorded (default) | Colour by `vessel_count` band, the number of listed vessels GUR connects to the port, from 1 to 506. The default, because it is the question this collection exists to answer. |
| Russian or foreign | Dark where `is_russian` is true (126 of 1,286 ports), light where it is false. |
| Distinct vessels, by size | One colour. Circle radius scales with the square root of `vessel_count`, the same field as the default style, read through size instead of a colour band. |
| Country | Colour by `country`. GUR's own spellings mix case and naming style: 'russia' (126 ports), 'PRC' (121, China), 'Turkey' (100), 'USA' (33, the United States). Shown as published; the 10 most common countries are coloured, the rest fall back to gray. |
| Every recorded port | One colour for every port. docs/style-checkpoint.md names 'latest visit year' here, but GUR gives no date anywhere in this collection or in gur-port-visits (see both AGENTS.md files), so this plain backdrop stands in its place. |

## Source and license

Producer: [Defence Intelligence of Ukraine (GUR), War & Sanctions portal](https://war-sanctions.gur.gov.ua).
Original source: [GUR War & Sanctions: ports called at by listed vessels](https://war-sanctions.gur.gov.ua).

Mirrored release: **see collection.json `updated`**.

The producer publishes no license and no terms of use for this data. See the producer's own page: https://war-sanctions.gur.gov.ua. No license, terms-of-use or copyright statement found anywhere on https://war-sanctions.gur.gov.ua: checked the homepage (/en) and the Rostec section footer on 2026-12-11; both footers show only navigation and social links, no legal text. Maintainer decision 2026-12-11: publish rights-reserved with attribution, research-use notice and a takedown contact. Best available takedown contact: war-sanctions@gur.gov.ua, reported by statewatch.org.ua covering the portal's 2026 relaunch (https://statewatch.org.ua/en/publications/novyny/sanktsii/hur-perezapustylo-portal-viyna-i-sanktsii); not itself seen on a GUR-owned page, so treat as researched, not attested, until confirmed directly on the site.

Attribution: *Source: Defence Intelligence of Ukraine (GUR), War & Sanctions portal, war-sanctions.gur.gov.ua*

Cite as: *GUR War & Sanctions: ports called at by listed vessels.*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

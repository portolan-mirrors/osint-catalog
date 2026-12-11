# GUR shadow fleet: port visits

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-port-visits/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

**No license is granted.** All rights remain with Defence Intelligence of Ukraine (GUR), War & Sanctions portal. This catalog publishes the data for research, journalism and sanctions-compliance use, with the producer's attribution. The producer publishes no license and no terms of use for this data. See the producer's own page: https://war-sanctions.gur.gov.ua. Takedown on request: [open an issue](https://github.com/portolan-mirrors/osint-catalog/issues).

## What a row is

One row per vessel-port pair taken from a vessel's 'Visited ports' list on GUR. GUR gives no date for the call, so a row is an association, not a dated visit.

## Coverage

| Measure | Value |
|---|---|
| Vessel-port pairs | 20987 |
| With a position | 20987 |
| At a Russian port | 5238 (25.0%) |
| Distinct vessels | 1468 |
| Distinct ports | 1286 |
| With a vessel type | 20987 |
| Recorded an AIS shutdown | 18962 |
| With a vessel build year | 20961 |
| Vessel build year range | 1965.0 to 2026.0 |

Vessel types with the most pairs: Crude Oil Tanker (10184), Chemical/Oil Products Tanker (3522), General cargo ship (2857), Oil Products Tanker (2327), Bulk Carrier (564).

Ports with the most recorded pairs:

| Port | Country | Pairs |
|---|---|---|
| Ust-Luga | russia | 506 |
| Primorsk | russia | 475 |
| Novorossiysk | russia | 446 |
| Port Said | Egypt | 415 |
| Suez | Egypt | 286 |

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **There is no date.** GUR's 'Visited ports' list names ports with no
  date of call. A row says that GUR connects a vessel to a port. It does
  not say when, how often, or in what order. Neither this collection nor
  `gur-ports` can answer a question about recency.
- **`vessel_type`, `vessel_ais_shutdown`, `vessel_sanctioned_by` and
  `vessel_build_year` are copies, not values on the vessel-port
  association itself.** This builder reads them from `gur-vessels` at
  build time, joined on the vessel's `gur_id`, because the planned map
  styles for this collection need them and a MapLibre style cannot join
  across files. `gur-vessels` is authoritative. Re-run this builder after
  `gur-vessels` changes to refresh the copies.
- **This collection depends on `gur-vessels` being built first.** The
  builder fails with a clear message if the `gur-vessels` Parquet is
  missing.
- **A row with no geocoded port keeps a null geometry** rather than being
  dropped, the same rule as `gur-ports`.

## What this must not be used for

Do not use this collection to target anything or anyone. It records a
sanctions designation published by a state intelligence service.
Positions are as GUR published them, and this catalog has not verified
any position, any vessel-port connection, or any designation.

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
| GeoParquet | [`gur-port-visits.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-port-visits/gur-port-visits.parquet) | 0.3 MB |
| PMTiles | [`gur-port-visits.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-port-visits/gur-port-visits.pmtiles) | 0.5 MB |

Row count: 20,987 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Visits per position (default) | One colour. Circle radius scales with the square root of `port_visit_count`, 1 to 506. The default: every row sits exactly on its port's coordinate, so 20,987 rows draw at only 1,286 distinct positions, and a dot sized by count is how this style shows the stacking instead of hiding it. |
| Russian or foreign port | Dark where `is_russian` is true, light where it is false. |
| Vessel type | Colour by `vessel_type`, copied from gur-vessels. Crude Oil Tanker is the largest class, 10,184 of 20,987 rows. |
| Vessel build-year band | Colour by `vessel_build_year` band, copied from gur-vessels. |
| AIS shutdown recorded | Red where `vessel_ais_shutdown` is true, copied from gur-vessels. 18,962 of 20,987 rows score true: a weak driver, kept as a style and not the default. |

## Source and license

Producer: [Defence Intelligence of Ukraine (GUR), War & Sanctions portal](https://war-sanctions.gur.gov.ua).
Original source: [GUR War & Sanctions: vessel port visits](https://war-sanctions.gur.gov.ua).

Mirrored release: **see collection.json `updated`**.

The producer publishes no license and no terms of use for this data. See the producer's own page: https://war-sanctions.gur.gov.ua. No license, terms-of-use or copyright statement found anywhere on https://war-sanctions.gur.gov.ua: checked the homepage (/en) and the Rostec section footer on 2026-12-11; both footers show only navigation and social links, no legal text. Maintainer decision 2026-12-11: publish rights-reserved with attribution, research-use notice and a takedown contact. Best available takedown contact: war-sanctions@gur.gov.ua, reported by statewatch.org.ua covering the portal's 2026 relaunch (https://statewatch.org.ua/en/publications/novyny/sanktsii/hur-perezapustylo-portal-viyna-i-sanktsii); not itself seen on a GUR-owned page, so treat as researched, not attested, until confirmed directly on the site.

Attribution: *Source: Defence Intelligence of Ukraine (GUR), War & Sanctions portal, war-sanctions.gur.gov.ua*

Cite as: *GUR War & Sanctions: vessel port visits.*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

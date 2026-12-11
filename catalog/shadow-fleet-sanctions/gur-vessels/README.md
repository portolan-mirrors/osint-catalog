# GUR shadow fleet: vessels

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

**No license is granted.** All rights remain with Defence Intelligence of Ukraine (GUR), War & Sanctions portal. This catalog publishes the data for research, journalism and sanctions-compliance use, with the producer's attribution. The producer publishes no license and no terms of use for this data. See the producer's own page: https://war-sanctions.gur.gov.ua. Takedown on request: [open an issue](https://github.com/portolan-mirrors/osint-catalog/issues).

## What a row is

One row per tanker GUR has flagged as part of Russia's sanctions-evasion shadow fleet.

## Coverage

| Measure | Value |
|---|---|
| Vessels | 1488 |
| With a derived position | 1468 (98.7%) |
| In GUR's shadow-fleet listing | 896 (60.2%) |
| Sanctioned by at least one authority | 439 |
| Sanctioned by the EU | 0 |
| Sanctioned by the USA | 4 |
| Sanctioned by the UK | 2 |
| Sanctioned by Ukraine | 439 |
| Sanctioned by Switzerland | 0 |
| Sanctioned by Canada | 0 |
| Recorded an AIS shutdown | 1297 |
| Calling at Russian ports | 1286 |
| Build year range | 1965.0 to 2027.0 |

Vessel types with the most vessels: Crude Oil Tanker (629), Chemical/Oil Products Tanker (220), General cargo ship (220), Oil Products Tanker (176), LNG Tanker (45).

Current flags with the most vessels: russian federation (653), unknown (295), Sierra Leone (97), Cameroon (63), Panama (58).

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **There is no vessel coordinate from GUR.** The vessel detail page
  carries no latitude or longitude for the vessel itself. This catalog
  builds a MultiPoint from the coordinates of the vessel's visited ports,
  in `visited_ports`. A vessel with no geocoded visited port keeps a null
  geometry rather than being dropped.
- **`shadow_fleet` is a separate GUR listing, not a label on this page.**
  GUR keeps shadow-fleet vessels in a second section of its site. This
  catalog computes the flag by matching ids across both listings.
- **The per-authority sanction flags are derived.** `sanctioned_eu`,
  `sanctioned_us`, `sanctioned_uk`, `sanctioned_ua`, `sanctioned_ch` and
  `sanctioned_ca` come from a text match against `sanctioned_by`. GUR does
  not publish a separate field per authority.
- **`builder` holds a yard, not a country.** GUR labels the field
  'Builder (country)', but the value is the yard's name, as in 'Koyo
  Dockyard Co. Ltd'. This collection holds no builder country, because
  GUR publishes none.
- **`build_year` holds the first of several years.** GUR gives '2011 /
  2015 / 2020' when a vessel was rebuilt. One vessel's page shows 2800,
  which is GUR's own error, so that row is null.

## What this must not be used for

Do not use this collection to target anything or anyone. It records a
sanctions designation published by a state intelligence service. This
catalog has not verified any derived position, any sanctions flag, or any
other value against GUR's own records.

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
| GeoParquet | [`gur-vessels.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/gur-vessels.parquet) | 0.7 MB |
| PMTiles | [`gur-vessels.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/gur-vessels.pmtiles) | 10.4 MB |

Row count: 1,488 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Sanctioning bodies (default) | Colour by `sanctioning_bodies`, the count of the six per-authority flags that are true (0 to 2). Red marks a sanctioned vessel. The default, because it is the question this collection exists to answer. Weak: 1,049 of 1,488 vessels score 0, so most of the map reads as one colour. |
| Vessel type | Colour by `vessel_type`. Crude Oil Tanker is the largest class, 629 of 1,488 vessels. |
| Build year | Colour by `build_year` band. GUR gives several years for a rebuilt vessel; this column holds the first one. |
| Current flag | Colour by `flag_current`. GUR's own spellings mix case: 'russian federation' (653 vessels) sits beside 'Sierra Leone' (97) and 'unknown' (295). Shown as published. |
| AIS shutdown recorded | Red where `ais_shutdown` is true. Weak: 1,297 of 1,488 vessels score true, so this style separates little. |

## Source and license

Producer: [Defence Intelligence of Ukraine (GUR), War & Sanctions portal](https://war-sanctions.gur.gov.ua).
Original source: [GUR War & Sanctions: shadow-fleet vessels](https://war-sanctions.gur.gov.ua).

Mirrored release: **see collection.json `updated`**.

The producer publishes no license and no terms of use for this data. See the producer's own page: https://war-sanctions.gur.gov.ua. No license, terms-of-use or copyright statement found anywhere on https://war-sanctions.gur.gov.ua: checked the homepage (/en) and the Rostec section footer on 2026-12-11; both footers show only navigation and social links, no legal text. Maintainer decision 2026-12-11: publish rights-reserved with attribution, research-use notice and a takedown contact. Best available takedown contact: war-sanctions@gur.gov.ua, reported by statewatch.org.ua covering the portal's 2026 relaunch (https://statewatch.org.ua/en/publications/novyny/sanktsii/hur-perezapustylo-portal-viyna-i-sanktsii); not itself seen on a GUR-owned page, so treat as researched, not attested, until confirmed directly on the site.

Attribution: *Source: Defence Intelligence of Ukraine (GUR), War & Sanctions portal, war-sanctions.gur.gov.ua*

Cite as: *GUR War & Sanctions: shadow-fleet vessels.*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

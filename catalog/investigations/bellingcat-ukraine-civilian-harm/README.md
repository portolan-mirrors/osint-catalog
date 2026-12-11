# Bellingcat: civilian harm in Ukraine

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/investigations/bellingcat-ukraine-civilian-harm/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

**No license is granted.** All rights remain with Bellingcat. This catalog publishes the data for research, journalism and sanctions-compliance use, with the producer's attribution. The producer publishes no license and no terms of use for this data. See the producer's own page: https://ukraine.bellingcat.com/. Takedown on request: [open an issue](https://github.com/portolan-mirrors/osint-catalog/issues).

## What a row is

One incident of civilian harm in Ukraine that Bellingcat recorded on its
[TimeMap](https://ukraine.bellingcat.com/), built from open-source reporting
(social media, local and national news) and geolocated by Bellingcat's own
researchers. A row is Bellingcat's own record of a reported incident, not an
independent verification by this catalog.

## Coverage

| Measure | Value |
|---|---|
| Incidents | 2517 |
| With a position | 2514 |
| Date range | 2022-02-24 to 2025-07-09 |
| Distinct ids | 2514 (3 ids repeat across more than one row) |
| Flagged graphic | 358 (14.2%) |
| No place name recorded | 930 (36.9%) |
| No source link recorded | 1 |
| At latitude 0, longitude 0 | 2 |

Most common `impact` values: Residential (1126), Commercial (410), School or childcare (331), Roads/Highways/Transport (238), Industrial (182), Healthcare (142), Administrative (126), Cultural (108), Undefined (73), Religious (70).

Most common `weapon_system` values: Unknown (1300), Cluster munitions (117), Loitering munition (112), Cruise missile (82), Air strike (68), HE rocket artillery (62), Ballistic missile (49), Anti-air missile (40), Small arms (31), Incendiary munitions (16).

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **`id` is not a reliable unique key.** 2514 distinct ids
  across 2517 rows: a few ids repeat on rows with a different date or a
  different description. Use the row itself, not `id` alone, to identify a
  record.
- **`impact`, `weapon_system` and `sources` are JSON array text**, not
  Parquet list columns, so a reader must parse them (`from_json` in DuckDB,
  `json.loads` in Python) before filtering on a value inside them.
- **`description` is free text and may name individuals.** Bellingcat wrote
  it to describe the reported incident, and it can include the names of
  reporters, officials or residents quoted or described in the source
  reporting. This catalog carries the field exactly as Bellingcat published
  it. It does **not** parse, enrich, geocode, cross-reference or index this
  field, and it adds **no derived column** about any person it names, per
  this catalog's rule against columns that identify victims.
- **`graphic` is a content warning, not a data quality flag.** It marks that
  the media linked in `sources` for that record is graphic. Check it before
  following a source link.
- **Positions are Bellingcat's own geolocation**, not re-verified by this
  catalog. Every record in this mirror carries a latitude and a longitude,
  so `with_geom` equals the row count as of this build; that can change if a
  future Bellingcat update adds an incident with no position, which this
  builder keeps with a NULL geometry rather than dropping.
- **2 records carry latitude 0, longitude 0** ("Null
  Island"), which is not a real position in Ukraine. The source export has
  these as literal 0.0 values, not missing data, so this mirror keeps them
  as published rather than nulling or guessing a correction. A map built
  from this collection should filter them out or flag them separately.

## What this must not be used for

Do not use this collection to target, locate or harass any person, whether
named in `description` or associated with a reported incident. Positions
and descriptions are as reported by Bellingcat and have not been verified
by this catalog. This mirror exists for research, journalism and
sanctions-compliance use, consistent with the rights-reserved notice above.

## Licence

**No license is granted.** All rights remain with Bellingcat. This catalog publishes the data for research, journalism and sanctions-compliance use, with the producer's attribution. The producer publishes no license and no terms of use for this data. See the producer's own page: https://ukraine.bellingcat.com/. Takedown on request: [open an issue](https://github.com/portolan-mirrors/osint-catalog/issues).

## Where to fix the data

An error in Bellingcat's own reporting or geolocation belongs with
Bellingcat, through [bellingcat.com/contact](https://www.bellingcat.com/contact/).
A conversion error in this mirror belongs in
[an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this repository.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`bellingcat-ukraine-civilian-harm.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/investigations/bellingcat-ukraine-civilian-harm/bellingcat-ukraine-civilian-harm.parquet) | 0.3 MB |
| PMTiles | [`bellingcat-ukraine-civilian-harm.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/investigations/bellingcat-ukraine-civilian-harm/bellingcat-ukraine-civilian-harm.pmtiles) | 1.0 MB |

Row count: 2,517 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| What was hit (default) | Colour by the first category in `impact`. The default, because what was hit is the first question a reader asks. |
| Graphic media | Red where `graphic` is true. Check this before you follow a `sources` link. |
| Year | Colour by the year of the incident. |
| Weapon system | Colour by the first weapon in `weapon_system`. Most rows say Unknown, so this style separates few of them. |
| Every incident | One colour for every incident, for a backdrop under another layer. |

## Source and license

Producer: [Bellingcat](https://www.bellingcat.com/).
Original source: [Bellingcat: Civilian Harm in Ukraine (TimeMap)](https://ukraine.bellingcat.com/).
Original files:

- [TimeMap api.json (documented full download)](https://bellingcat-embeds.ams3.cdn.digitaloceanspaces.com/production/ukr/timemap/api.json)

Mirrored release: **see collection.json `updated`**.

The producer publishes no license and no terms of use for this data. See the producer's own page: https://ukraine.bellingcat.com/. No data license found; the repo README documents the download. Maintainer decision 2026-12-11: mirror rights-reserved.

Attribution: *could not verify. No producer-specified attribution wording was found for this dataset.*

Cite as: *Bellingcat: Civilian Harm in Ukraine (TimeMap).*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

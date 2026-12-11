# Sanctioned vessels: which lists name this ship?

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/sanctioned-vessels/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

**No license is granted.** All rights remain with Defence Intelligence of Ukraine (GUR), War & Sanctions portal, U.S. Department of the Treasury, Office of Foreign Assets Control, UK Foreign, Commonwealth & Development Office. This catalog publishes the data for research, journalism and sanctions-compliance use, with the producer's attribution. License: [Mixed licences of the three inputs: GUR rights-reserved, OFAC and the UK Sanctions List open (see this collection's README)](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/sanctioned-vessels/README.md#licences-of-the-three-inputs). Takedown on request: [open an issue](https://github.com/portolan-mirrors/osint-catalog/issues).

## What a row is

One vessel identity, keyed by IMO number, merged from 3 collections this
catalog already builds: [shadow-fleet-sanctions/gur-vessels](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/collection.json),
[shadow-fleet-sanctions/ofac-sdn-vessels-aircraft](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/collection.json)
(vessel rows only) and [shadow-fleet-sanctions/uk-sanctions-list](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/uk-sanctions-list/collection.json).
This is not a 4th sanctions list: every fact here already appears in 1 of
those 3 collections. This collection exists to answer 1 question in 1
query: which lists name this ship?

## Coverage

| Measure | Value |
|---|---|
| Vessels | 2,377 |
| Named by GUR | 1,488 |
| Named by OFAC (vessel rows) | 1,564 |
| Named by the UK Sanctions List | 694 |
| On exactly 1 list | 1,284 |
| On exactly 2 lists | 817 |
| On all 3 lists | 276 |
| With a position | 1,468 (61.8%) |

By exact combination of lists:

| `list_combo` | Vessels |
|---|---|
| `ofac` | 848 |
| `gur` | 424 |
| `gur+ofac` | 411 |
| `gur+uk` | 377 |
| `gur+ofac+uk` | 276 |
| `ofac+uk` | 29 |
| `uk` | 12 |

Vessel types with the most vessels (coalesced across the 3 lists):
Crude Oil Tanker (783), Chemical/Oil Products Tanker (220), General cargo ship (220), Oil Products Tanker (204), Fishing Vessel (159), LPG Tanker (93), Bulk Carrier (86), General Cargo (71).

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Matching: IMO only, no name matching

The join key is IMO number, cleaned to a bare 7-digit string. No name
matching of any kind is used anywhere in this builder: a shadow-fleet
vessel is renamed and reflagged often, which is exactly why GUR, OFAC
and the UK list each track it, and matching on a name would silently
merge 2 different ships or miss a real match. 2,359
of 2,377 rows have a usable IMO and could, in principle, match
another list; 18 rows carry no parseable IMO at all (a
GUR scrape artifact such as 'Updated:' or a non-IMO registry number like
'RS 130280' in GUR's own `imo` field, or no IMO published at all for a
handful of OFAC and 1 UK Sanctions List row) and are kept with only
their own source's fields populated, per AGENTS.md ("Keep every source
row").

## Licences of the three inputs

The producer has granted no license. This catalog hosts the data anyway, for research, journalism and sanctions-compliance use, with the producer's attribution and a takedown contact. All rights remain with the producer.

| Input collection | Rows used | Producer | License | Class |
|---|---|---|---|---|
| [`shadow-fleet-sanctions/gur-vessels`](../../shadow-fleet-sanctions/gur-vessels/README.md) | 1,488 | Defence Intelligence of Ukraine (GUR), War & Sanctions portal | [GUR War & Sanctions: shadow-fleet vessels: the producer states no license and no terms of use](https://war-sanctions.gur.gov.ua) | `rights-reserved` |
| [`shadow-fleet-sanctions/ofac-sdn-vessels-aircraft`](../../shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/README.md) | 1,564 | U.S. Department of the Treasury, Office of Foreign Assets Control | [US Government work (17 U.S.C. 105)](https://www.usa.gov/government-copyright) | `open` |
| [`shadow-fleet-sanctions/uk-sanctions-list`](../../shadow-fleet-sanctions/uk-sanctions-list/README.md) | 694 | UK Foreign, Commonwealth & Development Office | [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/) | `open` |

## Geometry

MultiPoint, aliased unchanged from gur-vessels' own derived geometry (the
ports GUR recorded a vessel calling at -- see that collection's own
README "Quirks" for why this is not a single reported position). No
input to this collection publishes a vessel's location: GUR, OFAC and the
UK Sanctions List all give a flag, an owner or a type, never a
coordinate. A vessel named only by OFAC and/or the UK list, with no GUR
record, carries a NULL geometry rather than an invented one.

## Quirks

- **This is a crosswalk, not a 4th list.** Every fact in `gur_*`,
  `ofac_*` and `uk_*` columns is copied, unmodified, from the collection
  that column names. Nothing here is independently verified against any
  producer.
- **`name`, `vessel_type`, `flag` and `build_year` are coalesced with a
  fixed precedence** (GUR, then OFAC, then the UK list). This is this
  catalog's own choice of which value to show first, not a judgment that
  any one list is more accurate; the 3 lists' own values survive
  unmodified in the `gur_*`/`ofac_*`/`uk_*` columns.
- **OFAC's aircraft rows are excluded entirely.** `ofac-sdn-vessels-aircraft`
  carries aircraft alongside vessels; this collection keeps only its
  `subtype = 'vessel'` rows, because an aircraft is not a vessel and
  carries no IMO.
- **`gur_shadow_fleet` is NULL, not false, for a vessel GUR does not
  name.** Read a NULL here as "not applicable", never as "GUR checked and
  said no".
- **This collection's own `gpio check all`:** Spatial Order Analysis: | ℹ️  Spatial ordering not judged: this file has 1 row group. gpio checks spatial order from row-group statistics only from 8 row groups; a conformance validator such as rashid judges smaller files by their rows | Row groups: 1 | A typical query reads 100% of the bytes (efficiency undefined, area sum 1.00) | Spec Validation: | ✓ 40 checks passed

## What this must not be used for

Do not use this collection to target anything or anyone. It merges 3
sanctions/designation lists published by 2 governments and 1 state
intelligence service. This catalog has not independently verified any
vessel's identity, flag, ownership or sanctions status, and has not
re-checked any of the 3 lists' own coding. Positions, where present, are
GUR's own derived ports-visited geometry, not a verified real-time
location.

## Where to fix the data

Errors belong upstream, with the list that names the vessel (see each
input collection's own README for its own contact route). A merge or
matching error belongs in [an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this
repository.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`sanctioned-vessels.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/sanctioned-vessels/sanctioned-vessels.parquet) | 0.1 MB |
| PMTiles | [`sanctioned-vessels.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/sanctioned-vessels/sanctioned-vessels.pmtiles) | 10.5 MB |

Row count: 2,377 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Number of lists (default) | Colour by `list_count` (1 to 3): how many of the 3 sanctions/designation lists name this vessel. The default, because it is the question this collection exists to answer. |
| Which lists | Colour by `list_combo`: exactly which combination of GUR, OFAC and the UK Sanctions List names this vessel. A qualitative palette, because the 7 combinations have no natural order. |
| Vessel type | Colour by the coalesced `vessel_type` (GUR's own value, then OFAC's, then the UK list's `ship_type`, in that precedence). |
| GUR shadow-fleet listing | Red where GUR's own separate shadow-fleet section also flags this vessel (`gur_shadow_fleet`). Gray/fallback for a vessel GUR does not name at all: `gur_shadow_fleet` is NULL, not false, for those rows. |
| Build year | Colour by the coalesced `build_year` band (GUR's own value, then OFAC's `year_built`, then the UK list's). |

## Source and license

Producer: [Defence Intelligence of Ukraine (GUR), War & Sanctions portal](https://war-sanctions.gur.gov.ua), [U.S. Department of the Treasury, Office of Foreign Assets Control](https://ofac.treasury.gov/), [UK Foreign, Commonwealth & Development Office](https://www.gov.uk/government/organisations/foreign-commonwealth-development-office).
Original source: [Sanctioned vessels crosswalk (GUR, OFAC, UK) by IMO](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/collections/build_sanctioned-vessels.py).

Mirrored release: **Merged at build time from each input's current release; see collection.json input_versions and derived_at for exactly which release of each**.

License: [Mixed licences of the three inputs: GUR rights-reserved, OFAC and the UK Sanctions List open (see this collection's README)](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/sanctioned-vessels/README.md#licences-of-the-three-inputs). AGENTS.md 'Licenses: prominent, not structural' makes a derived collection carry the most restrictive class of its inputs. GUR's War & Sanctions portal (gur-vessels, gur-port-visits) grants no licence (rights-reserved); OFAC's SDN list (ofac-sdn-vessels-aircraft) is a US Government work and the UK Sanctions List (uk-sanctions-list) is OGL v3.0 (both open). tools/derived_common.py check_license_class(), called from the builder, computes rights-reserved from the registry and would raise if this entry disagreed. Recomputed at each rebuild, not fixed to 1 extraction date.

Attribution: *Source: Defence Intelligence of Ukraine (GUR), War & Sanctions portal, war-sanctions.gur.gov.ua; U.S. Department of the Treasury, Office of Foreign Assets Control (OFAC), Specially Designated Nationals and Blocked Persons (SDN) List; UK Foreign, Commonwealth & Development Office (FCDO), UK Sanctions List. This catalog built the crosswalk by IMO; it did not produce any of the three underlying lists.*

Cite as: *Cite the input list(s) a row's named_by_gur/named_by_ofac/named_by_uk columns name, not this collection: GUR War & Sanctions portal (shadow-fleet-sanctions/gur-vessels in this catalog), OFAC SDN List (shadow-fleet-sanctions/ofac-sdn-vessels-aircraft), UK Sanctions List (shadow-fleet-sanctions/uk-sanctions-list).*

This collection is not a format conversion of one producer's file. It is this catalog's own IMO crosswalk of 3 already-built sanctions/designation lists (gur-vessels, ofac-sdn-vessels-aircraft, uk-sanctions-list), one row per distinct vessel identity, with a named_by_<list> boolean per list and a list_count. gur-port-visits is a 4th declared input used only as the origin of gur-vessels' own derived MultiPoint geometry (ports visited), not as a 4th sanctions list. No row's own fields are reinterpreted beyond IMO cleaning (tools/collections/sanctions_common.clean_imo) and the coalesce precedence documented in the collection's own README/AGENTS.md.
The producer does not endorse this mirror.

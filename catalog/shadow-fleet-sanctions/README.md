# Shadow fleet and sanctions

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/catalog.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

Vessels, companies, masters and aircraft under sanction or suspected of evading it, and the ports they called at. The core is the [Defence Intelligence of Ukraine (GUR) War & Sanctions portal](https://war-sanctions.gur.gov.ua), which lists shadow-fleet vessels, the ports they visited, their owners and operators, and their masters. GUR grants no license, so these collections carry the `rights-reserved` class: published with attribution for research and sanctions-compliance use, with a takedown contact, and `gur-masters` drops personal fields the sanctions designation does not need. The [OFAC Sanctions List](https://sanctionslist.ofac.treas.gov/) and the [UK Sanctions List](https://www.gov.uk/government/publications/the-uk-sanctions-list) add designated vessels and aircraft under open terms, and a crosswalk joins all three lists by IMO number. A reader asks this group: which sanctioned ship called at this port, and who owns it.

## Collections

| Collection | Source | License | Class | Rows | Docs |
|---|---|---|---|---:|---|
| [GUR shadow fleet: vessels](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/collection.json) | [GUR War & Sanctions: shadow-fleet vessels](https://war-sanctions.gur.gov.ua) | other | `rights-reserved` | 1,488 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-vessels/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-vessels/AGENTS.md) |
| [GUR shadow fleet: ports visited](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/collection.json) | [GUR War & Sanctions: ports called at by listed vessels](https://war-sanctions.gur.gov.ua) | other | `rights-reserved` | 1,286 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-ports/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-ports/AGENTS.md) |
| [GUR shadow fleet: port visits](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-port-visits/collection.json) | [GUR War & Sanctions: vessel port visits](https://war-sanctions.gur.gov.ua) | other | `rights-reserved` | 20,987 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-port-visits/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-port-visits/AGENTS.md) |
| [GUR shadow fleet: owners, managers and operators](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-companies/collection.json) | [GUR War & Sanctions: owners, managers and operators](https://war-sanctions.gur.gov.ua) | other | `rights-reserved` | 1,529 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-companies/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-companies/AGENTS.md) |
| [GUR shadow fleet: ship masters](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-masters/collection.json) | [GUR War & Sanctions: ship masters (dob and tin dropped)](https://war-sanctions.gur.gov.ua) | other | `rights-reserved` | 545 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-masters/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-masters/AGENTS.md) |
| [OFAC SDN list: vessels and aircraft](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/collection.json) | [OFAC SDN and Consolidated lists: vessels and aircraft](https://sanctionslist.ofac.treas.gov/) | [US Government work (17 U.S.C. 105)](https://www.usa.gov/government-copyright) | `open` | 1,906 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/AGENTS.md) |
| [UK Sanctions List: ships](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/uk-sanctions-list/collection.json) | [UK Sanctions List (FCDO): designated ships and entities](https://www.gov.uk/government/publications/the-uk-sanctions-list) | [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/) | `open` | 694 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/uk-sanctions-list/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/uk-sanctions-list/AGENTS.md) |
| [Sanctioned vessels: which lists name this ship?](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/sanctioned-vessels/collection.json) | [Sanctioned vessels crosswalk (GUR, OFAC, UK) by IMO](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/collections/build_sanctioned-vessels.py) | [Mixed licences of the three inputs: GUR rights-reserved, OFAC and the UK Sanctions List open (see this collection's README)](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/sanctioned-vessels/README.md#licences-of-the-three-inputs) | `rights-reserved` | 2,377 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/sanctioned-vessels/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/sanctioned-vessels/AGENTS.md) |
| [GUR: enterprises supplying foreign weapon components](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-weapon-components/collection.json) | [GUR War & Sanctions: foreign components in Russian weapons (lead)](https://war-sanctions.gur.gov.ua) | other | `rights-reserved` | 685 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-weapon-components/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-weapon-components/AGENTS.md) |
| [GUR: Russian UAV manufacturers](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-unmanned-systems/collection.json) | [GUR War & Sanctions: Russian UAV-manufacturer enterprises (lead)](https://war-sanctions.gur.gov.ua/en/uav/companies) | other | `rights-reserved` | 179 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-unmanned-systems/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-unmanned-systems/AGENTS.md) |
| [GUR: Rostec-linked entities](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-rostec/collection.json) | [GUR War & Sanctions: Rostec-affiliated enterprises (lead)](https://war-sanctions.gur.gov.ua/en/rostec) | other | `rights-reserved` | 836 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-rostec/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-rostec/AGENTS.md) |

### Planned, not yet built

- `shadow-fleet-sanctions/gur-aircraft` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)), `mirror`, `rights-reserved`

Each built collection you can query in place over HTTP has a GeoParquet or COG file, a
PMTiles file for maps, and several map styles. Open one in the
[data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/catalog.json) to see the styles and download the files. A
`reference` or `link-only` collection has no files: see the Licenses section below.

## Licenses

There is no single license. A collection's own terms govern its use, and combining
collections combines their obligations. Every built collection states its license in
`license`, in its README, in a `rel: license` link, and as a `license:<class>` keyword:

| Keyword | What it means |
|---|---|
| `license:open` | Public domain, CC0, CC BY or OGL. GDELT's own terms count as open too. Use it for anything, with attribution where the producer asks for it. |
| `license:share-alike` | ODbL or CC BY-SA. Attribution, and a derived database must be released under the same terms. |
| `license:noncommercial` | Any non-commercial term. Not usable in a commercial product. |
| `license:rights-reserved` | The producer has granted no license. This catalog hosts the data anyway, for research, journalism and sanctions-compliance use, with the producer's attribution and a takedown contact. All rights remain with the producer. |
| `license:link-only` | The producer's terms forbid redistribution, so no data is mirrored here. The collection holds the metadata and links to the producer's own download. |

A `link-only` collection carries no data at all: it holds the metadata, a link to the
producer's own page, and a link to the open alternative in this catalog, if there is one.
An entry not yet built still carries its `license_class` in the registry, so the table
below lists every planned collection, not only what exists today.

| Collection | Group | License | Class |
|---|---|---|---|
| [GUR shadow fleet: vessels](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/collection.json) | Shadow fleet and sanctions | other | `rights-reserved` |
| [GUR shadow fleet: ports visited](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/collection.json) | Shadow fleet and sanctions | other | `rights-reserved` |
| [GUR shadow fleet: port visits](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-port-visits/collection.json) | Shadow fleet and sanctions | other | `rights-reserved` |
| [GUR shadow fleet: owners, managers and operators](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-companies/collection.json) | Shadow fleet and sanctions | other | `rights-reserved` |
| [GUR shadow fleet: ship masters](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-masters/collection.json) | Shadow fleet and sanctions | other | `rights-reserved` |
| [OFAC SDN list: vessels and aircraft](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/collection.json) | Shadow fleet and sanctions | [US Government work (17 U.S.C. 105)](https://www.usa.gov/government-copyright) | `open` |
| [UK Sanctions List: ships](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/uk-sanctions-list/collection.json) | Shadow fleet and sanctions | [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/) | `open` |
| [Sanctioned vessels: which lists name this ship?](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/sanctioned-vessels/collection.json) | Shadow fleet and sanctions | [Mixed licences of the three inputs: GUR rights-reserved, OFAC and the UK Sanctions List open (see this collection's README)](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/sanctioned-vessels/README.md#licences-of-the-three-inputs) | `rights-reserved` |
| `shadow-fleet-sanctions/gur-aircraft` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | other | `rights-reserved` |
| [GUR: enterprises supplying foreign weapon components](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-weapon-components/collection.json) | Shadow fleet and sanctions | other | `rights-reserved` |
| [GUR: Russian UAV manufacturers](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-unmanned-systems/collection.json) | Shadow fleet and sanctions | other | `rights-reserved` |
| [GUR: Rostec-linked entities](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-rostec/collection.json) | Shadow fleet and sanctions | other | `rights-reserved` |

## The other groups

- [Conflict events](../conflict-events/README.md), 6 built of 7 planned
- [GDELT event archive](../gdelt/README.md), 1 built of 6 planned
- [Damage assessments](../damage-assessments/README.md), 5 built of 5 planned
- [OSINT investigations](../investigations/README.md), 3 built of 4 planned
- [Conflict signals](../signals/README.md), 2 built of 2 planned
- [Reference layers](../reference/README.md), 8 built of 8 planned

See the [catalog README](../README.md) for every collection, every license and every mode.

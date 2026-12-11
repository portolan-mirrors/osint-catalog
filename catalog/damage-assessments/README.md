# Damage assessments

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/catalog.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

Satellite-derived assessments of structural damage, compiled by the [United Nations Satellite Centre (UNOSAT)](https://unosat.org/) for active conflicts. UNOSAT already publishes its full Rapid Mapping Archive as a Portolan catalog, so this group hosts `slice` collections, not a re-mirror: the Gaza, Ukraine, Sudan and Syria events only, with the open and share-alike damage layers UNOSAT itself publishes. Each slice links back to the upstream UNOSAT collection and names it as a provider alongside UNOSAT. A planned addition mirrors conflict activations of the [Copernicus Emergency Management Service](https://rapidmapping.emergency.copernicus.eu/). A reader asks this group: was there damage here, and when was it assessed.

## Collections

| Collection | Source | License | Class | Rows | Docs |
|---|---|---|---|---:|---|
| [UNOSAT damage assessment: Gaza Strip](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-gaza-damage/collection.json) | [UNOSAT damage assessments: Gaza Strip](https://data.humdata.org/organization/unosat) | [CC BY-SA (as the source HDX datasets state it, no version)](https://opendefinition.org/licenses/cc-by-sa/) | `share-alike` | 804,562 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/damage-assessments/unosat-gaza-damage/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/damage-assessments/unosat-gaza-damage/AGENTS.md) |
| [UNOSAT damage assessment: Ukraine](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-ukraine-damage/collection.json) | [UNOSAT damage assessments: Ukraine](https://data.humdata.org/organization/unosat) | [CC BY-SA (as the source HDX datasets state it, no version)](https://opendefinition.org/licenses/cc-by-sa/) | `share-alike` | 15,754 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/damage-assessments/unosat-ukraine-damage/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/damage-assessments/unosat-ukraine-damage/AGENTS.md) |
| [UNOSAT damage assessment: Sudan](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-sudan-damage/collection.json) | [UNOSAT damage assessments: Sudan](https://data.humdata.org/organization/unosat) | [CC BY-SA (the upstream collection's `license` field reads 'other', but its `license` link resolves to this)](https://opendefinition.org/licenses/cc-by-sa/) | `share-alike` | 23,646 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/damage-assessments/unosat-sudan-damage/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/damage-assessments/unosat-sudan-damage/AGENTS.md) |
| [UNOSAT damage assessment: Syria](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-syria-damage/collection.json) | [UNOSAT damage assessments: Syria](https://data.humdata.org/organization/unosat) | [CC BY-SA (as the source HDX datasets state it, no version)](https://opendefinition.org/licenses/cc-by-sa/) | `share-alike` | 315,025 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/damage-assessments/unosat-syria-damage/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/damage-assessments/unosat-syria-damage/AGENTS.md) |
| [Copernicus EMS damage grading: conflict activations](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/copernicus-ems-conflict/collection.json) | [Copernicus EMS rapid mapping, conflict activations](https://rapidmapping.emergency.copernicus.eu/) | [Copernicus EMS Terms and Conditions](https://mapping.emergency.copernicus.eu/terms-and-conditions/) | `open` | 46,160 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/damage-assessments/copernicus-ems-conflict/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/damage-assessments/copernicus-ems-conflict/AGENTS.md) |

Each built collection you can query in place over HTTP has a GeoParquet or COG file, a
PMTiles file for maps, and several map styles. Open one in the
[data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/catalog.json) to see the styles and download the files. A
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
| [UNOSAT damage assessment: Gaza Strip](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-gaza-damage/collection.json) | Damage assessments | [CC BY-SA (as the source HDX datasets state it, no version)](https://opendefinition.org/licenses/cc-by-sa/) | `share-alike` |
| [UNOSAT damage assessment: Ukraine](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-ukraine-damage/collection.json) | Damage assessments | [CC BY-SA (as the source HDX datasets state it, no version)](https://opendefinition.org/licenses/cc-by-sa/) | `share-alike` |
| [UNOSAT damage assessment: Sudan](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-sudan-damage/collection.json) | Damage assessments | [CC BY-SA (the upstream collection's `license` field reads 'other', but its `license` link resolves to this)](https://opendefinition.org/licenses/cc-by-sa/) | `share-alike` |
| [UNOSAT damage assessment: Syria](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-syria-damage/collection.json) | Damage assessments | [CC BY-SA (as the source HDX datasets state it, no version)](https://opendefinition.org/licenses/cc-by-sa/) | `share-alike` |
| [Copernicus EMS damage grading: conflict activations](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/copernicus-ems-conflict/collection.json) | Damage assessments | [Copernicus EMS Terms and Conditions](https://mapping.emergency.copernicus.eu/terms-and-conditions/) | `open` |

## The other groups

- [Conflict events](../conflict-events/README.md), 6 built of 7 planned
- [GDELT event archive](../gdelt/README.md), 1 built of 6 planned
- [Shadow fleet and sanctions](../shadow-fleet-sanctions/README.md), 11 built of 12 planned
- [OSINT investigations](../investigations/README.md), 3 built of 4 planned
- [Conflict signals](../signals/README.md), 2 built of 2 planned
- [Reference layers](../reference/README.md), 8 built of 8 planned

See the [catalog README](../README.md) for every collection, every license and every mode.

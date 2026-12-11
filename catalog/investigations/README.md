# OSINT investigations

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/investigations/catalog.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

Incident-level records built by named investigative teams from verified open-source footage and documents, rather than from a government or news feed. [Bellingcat](https://www.bellingcat.com/)'s Civilian Harm in Ukraine TimeMap anchors the group. The [Centre for Information Resilience](https://www.info-res.org/)'s Sudan Witness project and [GeoConfirmed](https://geoconfirmed.org/)'s geolocated footage add incidents for Sudan and for multiple conflicts. The [ICIJ Offshore Leaks Database](https://offshoreleaks.icij.org/pages/database) adds the corporate and ownership trail behind sanctioned entities, under ODbL and CC BY-SA. Bellingcat, CIR and GeoConfirmed publish no license for their exports, so those collections carry the `rights-reserved` class, with attribution and a takedown contact. A reader asks this group: who documented this incident, and what footage or record backs it.

## Collections

| Collection | Source | License | Class | Rows | Docs |
|---|---|---|---|---:|---|
| [Bellingcat: civilian harm in Ukraine](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/investigations/bellingcat-ukraine-civilian-harm/collection.json) | [Bellingcat: Civilian Harm in Ukraine (TimeMap)](https://ukraine.bellingcat.com/) | other | `rights-reserved` | 2,517 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/investigations/bellingcat-ukraine-civilian-harm/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/investigations/bellingcat-ukraine-civilian-harm/AGENTS.md) |
| [CIR Sudan Witness incidents](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/investigations/cir-sudan-witness/collection.json) | [CIR Sudan Witness incidents](https://sudanwitness.info-res.org/datasets) | other | `rights-reserved` | 2,162 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/investigations/cir-sudan-witness/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/investigations/cir-sudan-witness/AGENTS.md) |
| [ICIJ Offshore Leaks: entities](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/investigations/icij-offshore-leaks/collection.json) | [ICIJ Offshore Leaks Database](https://offshoreleaks.icij.org/pages/database) | [CC BY-SA 3.0 (contents); database structure under ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1.0/)](http://creativecommons.org/licenses/by-sa/3.0/) | `share-alike` | 814,344 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/investigations/icij-offshore-leaks/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/investigations/icij-offshore-leaks/AGENTS.md) |

### Planned, not yet built

- `investigations/geoconfirmed` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/investigations.json)), `mirror`, `rights-reserved`

Each built collection you can query in place over HTTP has a GeoParquet or COG file, a
PMTiles file for maps, and several map styles. Open one in the
[data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/investigations/catalog.json) to see the styles and download the files. A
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
| [Bellingcat: civilian harm in Ukraine](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/investigations/bellingcat-ukraine-civilian-harm/collection.json) | OSINT investigations | other | `rights-reserved` |
| [CIR Sudan Witness incidents](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/investigations/cir-sudan-witness/collection.json) | OSINT investigations | other | `rights-reserved` |
| `investigations/geoconfirmed` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/investigations.json)) | OSINT investigations | other | `rights-reserved` |
| [ICIJ Offshore Leaks: entities](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/investigations/icij-offshore-leaks/collection.json) | OSINT investigations | [CC BY-SA 3.0 (contents); database structure under ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1.0/)](http://creativecommons.org/licenses/by-sa/3.0/) | `share-alike` |

## The other groups

- [Conflict events](../conflict-events/README.md), 6 built of 7 planned
- [GDELT event archive](../gdelt/README.md), 1 built of 6 planned
- [Shadow fleet and sanctions](../shadow-fleet-sanctions/README.md), 11 built of 12 planned
- [Damage assessments](../damage-assessments/README.md), 5 built of 5 planned
- [Conflict signals](../signals/README.md), 2 built of 2 planned
- [Reference layers](../reference/README.md), 8 built of 8 planned

See the [catalog README](../README.md) for every collection, every license and every mode.

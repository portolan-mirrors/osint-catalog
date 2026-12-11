# Shadow fleet and sanctions

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/catalog.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

Vessels, companies, masters and aircraft under sanction or suspected of evading it, and the ports they called at. The core is the [Defence Intelligence of Ukraine (GUR) War & Sanctions portal](https://war-sanctions.gur.gov.ua), which lists shadow-fleet vessels, the ports they visited, their owners and operators, and their masters. GUR grants no license, so these collections carry the `rights-reserved` class: published with attribution for research and sanctions-compliance use, with a takedown contact, and `gur-masters` drops personal fields the sanctions designation does not need. The [OFAC Sanctions List](https://sanctionslist.ofac.treas.gov/) and the [UK Sanctions List](https://www.gov.uk/government/publications/the-uk-sanctions-list) add designated vessels and aircraft under open terms, and a crosswalk joins all three lists by IMO number. A reader asks this group: which sanctioned ship called at this port, and who owns it.

## Collections

| Collection | Source | License | Class | Rows | Docs |
|---|---|---|---|---:|---|
| *none built yet* | — | — | — | — | — |

### Planned, not yet built

- `shadow-fleet-sanctions/gur-vessels` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)), `mirror`, `rights-reserved`
- `shadow-fleet-sanctions/gur-ports` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)), `mirror`, `rights-reserved`
- `shadow-fleet-sanctions/gur-port-visits` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)), `mirror`, `rights-reserved`
- `shadow-fleet-sanctions/gur-companies` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)), `mirror`, `rights-reserved`
- `shadow-fleet-sanctions/gur-masters` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)), `mirror`, `rights-reserved`
- `shadow-fleet-sanctions/ofac-sdn-vessels-aircraft` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)), `mirror`, `open`
- `shadow-fleet-sanctions/uk-sanctions-list` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)), `mirror`, `open`
- `shadow-fleet-sanctions/sanctioned-vessels` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)), `mirror`, `rights-reserved`
- `shadow-fleet-sanctions/gur-aircraft` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)), `mirror`, `rights-reserved`
- `shadow-fleet-sanctions/gur-weapon-components` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)), `mirror`, `rights-reserved`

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
| `shadow-fleet-sanctions/gur-vessels` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | proprietary | `rights-reserved` |
| `shadow-fleet-sanctions/gur-ports` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | proprietary | `rights-reserved` |
| `shadow-fleet-sanctions/gur-port-visits` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | proprietary | `rights-reserved` |
| `shadow-fleet-sanctions/gur-companies` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | proprietary | `rights-reserved` |
| `shadow-fleet-sanctions/gur-masters` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | proprietary | `rights-reserved` |
| `shadow-fleet-sanctions/ofac-sdn-vessels-aircraft` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | other | `open` |
| `shadow-fleet-sanctions/uk-sanctions-list` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | OGL-UK-3.0 | `open` |
| `shadow-fleet-sanctions/sanctioned-vessels` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | proprietary | `rights-reserved` |
| `shadow-fleet-sanctions/gur-aircraft` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | proprietary | `rights-reserved` |
| `shadow-fleet-sanctions/gur-weapon-components` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | proprietary | `rights-reserved` |

## The other groups

- [Conflict events](../conflict-events/README.md), 0 built of 7 planned
- [GDELT event archive](../gdelt/README.md), 0 built of 7 planned
- [Damage assessments](../damage-assessments/README.md), 0 built of 5 planned
- [OSINT investigations](../investigations/README.md), 0 built of 4 planned
- [Frontlines](../frontlines/README.md), 0 built of 2 planned
- [Conflict signals](../signals/README.md), 0 built of 2 planned
- [Reference layers](../reference/README.md), 0 built of 8 planned

See the [catalog README](../README.md) for every collection, every license and every mode.

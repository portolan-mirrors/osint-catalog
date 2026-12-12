# Conflict signals

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/signals/catalog.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

Near-real-time indicators that something is happening on the ground, short of a coded event record. [NASA's Fire Information for Resource Management System (FIRMS)](https://firms.modaps.eosdis.nasa.gov/) already exists as a Portolan catalog, so this group hosts a `slice`: VIIRS fire detections filtered to four conflict-zone bounding boxes (Ukraine, Gaza-Israel-Lebanon, Sudan, Myanmar), open under CC0. The group also mirrors a Ukraine air-raid alert history compiled from official and volunteer sources under the MIT license. A reader asks this group: was there a fire or an alert here around the time of the event, as a signal to check against the conflict-events and damage-assessments groups.

## Collections

| Collection | Source | License | Class | Rows | Docs |
|---|---|---|---|---:|---|
| [FIRMS conflict-zone fire detections (VIIRS slice)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/signals/firms-conflict-fires/collection.json) | [NASA FIRMS VIIRS detections in conflict zones](https://firms.modaps.eosdis.nasa.gov/) | [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/) | `open` | 127,209 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/signals/firms-conflict-fires/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/signals/firms-conflict-fires/AGENTS.md) |
| [Ukraine air-raid alerts, by oblast](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/signals/ukraine-air-raid-alerts/collection.json) | [Ukraine air-raid alert history (official dataset)](https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset) | [MIT License](https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset/blob/main/LICENSE) | `open` | 25 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/signals/ukraine-air-raid-alerts/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/signals/ukraine-air-raid-alerts/AGENTS.md) |

Each built collection you can query in place over HTTP has a GeoParquet or COG file, a
PMTiles file for maps, and several map styles. Open one in the
[data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/signals/catalog.json) to see the styles and download the files. A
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
| [FIRMS conflict-zone fire detections (VIIRS slice)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/signals/firms-conflict-fires/collection.json) | Conflict signals | [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/) | `open` |
| [Ukraine air-raid alerts, by oblast](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/signals/ukraine-air-raid-alerts/collection.json) | Conflict signals | [MIT License](https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset/blob/main/LICENSE) | `open` |

## The other groups

- [Conflict events](../conflict-events/README.md), 6 built of 7 planned
- [GDELT event archive](../gdelt/README.md), 1 built of 6 planned
- [Shadow fleet and sanctions](../shadow-fleet-sanctions/README.md), 11 built of 12 planned
- [Damage assessments](../damage-assessments/README.md), 5 built of 5 planned
- [OSINT investigations](../investigations/README.md), 3 built of 4 planned
- [Reference layers](../reference/README.md), 8 built of 8 planned

See the [catalog README](../README.md) for every collection, every license and every mode.

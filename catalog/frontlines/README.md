# Frontlines

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/frontlines/catalog.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

Who controls this ground, as of this date. Both of this group's sources, [DeepStateMap](https://deepstatemap.live/) and the [Institute for the Study of War (ISW)](https://www.understandingwar.org/) and AEI Critical Threats' assessed control-of-terrain maps, publish terms that forbid redistribution: DeepState's license bars unauthorized distribution, publication or proxying of its API, and ISW requires written consent for any use of its geodata. Both collections in this group are therefore `link-only`: no geometry is hosted here, only `collection.json`, a README and an AGENTS.md pointing at the producer's own map and license terms. A reader who needs the frontline polygon itself must follow the link to DeepStateMap or ISW directly.

## Collections

| Collection | Source | License | Class | Rows | Docs |
|---|---|---|---|---:|---|
| [DeepStateMap: occupied territory and frontline (link-only)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/frontlines/deepstatemap/collection.json) | [DeepStateMap occupied territory and frontline](https://deepstatemap.live/) | [DeepStateMap terms of use (no redistribution without written consent)](https://deepstatemap.live/license-en.html) | `link-only` | — | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/frontlines/deepstatemap/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/frontlines/deepstatemap/AGENTS.md) |
| [ISW/CTP assessed control of terrain in Ukraine (link-only)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/frontlines/isw-control-of-terrain/collection.json) | [ISW/CTP assessed control of terrain in Ukraine](https://www.understandingwar.org/) | [ISW ArcGIS item license statement (no use without written consent)](https://www.arcgis.com/home/item.html?id=9f04944a2fe84edab9da31750c2b15eb) | `link-only` | — | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/frontlines/isw-control-of-terrain/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/frontlines/isw-control-of-terrain/AGENTS.md) |

Each built collection you can query in place over HTTP has a GeoParquet or COG file, a
PMTiles file for maps, and several map styles. Open one in the
[data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/frontlines/catalog.json) to see the styles and download the files. A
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
| [DeepStateMap: occupied territory and frontline (link-only)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/frontlines/deepstatemap/collection.json) | Frontlines | [DeepStateMap terms of use (no redistribution without written consent)](https://deepstatemap.live/license-en.html) | `link-only` |
| [ISW/CTP assessed control of terrain in Ukraine (link-only)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/frontlines/isw-control-of-terrain/collection.json) | Frontlines | [ISW ArcGIS item license statement (no use without written consent)](https://www.arcgis.com/home/item.html?id=9f04944a2fe84edab9da31750c2b15eb) | `link-only` |

## The other groups

- [Conflict events](../conflict-events/README.md), 2 built of 7 planned
- [GDELT event archive](../gdelt/README.md), 0 built of 7 planned
- [Shadow fleet and sanctions](../shadow-fleet-sanctions/README.md), 7 built of 12 planned
- [Damage assessments](../damage-assessments/README.md), 2 built of 5 planned
- [OSINT investigations](../investigations/README.md), 1 built of 4 planned
- [Conflict signals](../signals/README.md), 0 built of 2 planned
- [Reference layers](../reference/README.md), 0 built of 8 planned

See the [catalog README](../README.md) for every collection, every license and every mode.

# Conflict events

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/catalog.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

Coded records of political violence: who did what to whom, where, and when, with a fatality count. The curated anchor is the [Uppsala Conflict Data Program](https://ucdp.uu.se/)'s Georeferenced Event Dataset (GED) and its monthly Candidate release, both hand-coded and CC BY 4.0. [POLECAT](https://dataverse.harvard.edu/dataverse/POLECAT) adds a machine-coded weekly feed under CC0. The [Crowd Counting Consortium](https://ash.harvard.edu/programs/crowd-counting-consortium/) at Harvard Kennedy School and UConn adds US protest events, also CC0. [VIEWS](https://viewsforecasting.org/data/) adds fatality forecasts on [PRIO-GRID](https://grid.prio.org/) cells, under CC BY-SA 4.0, so a forecast can be checked against what UCDP later records. A reader asks this group: what happened here, when, and how many people were hurt. ACLED and the Global Terrorism Database are not mirrored here; their terms forbid a redistributable copy.

## Collections

| Collection | Source | License | Class | Rows | Docs |
|---|---|---|---|---:|---|
| [UCDP Georeferenced Event Dataset (GED)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/collection.json) | [UCDP Georeferenced Event Dataset (GED) Global 26.1](https://ucdp.uu.se/downloads/) | [license](https://creativecommons.org/licenses/by/4.0/) | `open` | 417,968 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/conflict-events/ucdp-ged/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/conflict-events/ucdp-ged/AGENTS.md) |
| [UCDP Candidate Events Dataset](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/collection.json) | [UCDP Candidate Events Dataset 26.0.x (monthly)](https://ucdp.uu.se/downloads/) | [license](https://creativecommons.org/licenses/by/4.0/) | `open` | 2,418 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/conflict-events/ucdp-candidate/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/conflict-events/ucdp-candidate/AGENTS.md) |
| [UCDP Violent Political Protest (VPP) GED](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-violent-political-protest/collection.json) | [UCDP Violent Political Protest GED](https://ucdp.uu.se/downloads/) | [license](https://creativecommons.org/licenses/by/4.0/) | `open` | 1,429 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/conflict-events/ucdp-violent-political-protest/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/conflict-events/ucdp-violent-political-protest/AGENTS.md) |
| [Crowd Counting Consortium (CCC) U.S. protest events](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/crowd-counting-consortium/collection.json) | [Crowd Counting Consortium protest events (US, 2017-)](https://dataverse.harvard.edu/dataverse/crowdcountingconsortium) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | `open` | 63,147 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/conflict-events/crowd-counting-consortium/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/conflict-events/crowd-counting-consortium/AGENTS.md) |
| [PRIO-GRID cells](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/priogrid-cells/collection.json) | [PRIO-GRID 0.5 degree cells](https://grid.prio.org/) | [ODC-By 1.0](https://opendatacommons.org/licenses/by/1-0/) | `open` | 259,200 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/conflict-events/priogrid-cells/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/conflict-events/priogrid-cells/AGENTS.md) |
| [VIEWS fatality forecasts on PRIO-GRID](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/views-forecasts/collection.json) | [VIEWS fatality forecasts, PRIO-GRID-month](https://viewsforecasting.org/data/) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | `share-alike` | 471,960 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/conflict-events/views-forecasts/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/conflict-events/views-forecasts/AGENTS.md) |

### Planned, not yet built

- `conflict-events/polecat` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/conflict-events.json)), `mirror`, `noncommercial`

Each built collection you can query in place over HTTP has a GeoParquet or COG file, a
PMTiles file for maps, and several map styles. Open one in the
[data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/catalog.json) to see the styles and download the files. A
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
| [UCDP Georeferenced Event Dataset (GED)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/collection.json) | Conflict events | [license](https://creativecommons.org/licenses/by/4.0/) | `open` |
| [UCDP Candidate Events Dataset](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/collection.json) | Conflict events | [license](https://creativecommons.org/licenses/by/4.0/) | `open` |
| [UCDP Violent Political Protest (VPP) GED](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-violent-political-protest/collection.json) | Conflict events | [license](https://creativecommons.org/licenses/by/4.0/) | `open` |
| `conflict-events/polecat` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/conflict-events.json)) | Conflict events | CC0-1.0, but see license_note: the record's own notesText restricts use | `noncommercial` |
| [Crowd Counting Consortium (CCC) U.S. protest events](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/crowd-counting-consortium/collection.json) | Conflict events | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | `open` |
| [PRIO-GRID cells](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/priogrid-cells/collection.json) | Conflict events | [ODC-By 1.0](https://opendatacommons.org/licenses/by/1-0/) | `open` |
| [VIEWS fatality forecasts on PRIO-GRID](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/views-forecasts/collection.json) | Conflict events | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | `share-alike` |

## The other groups

- [GDELT event archive](../gdelt/README.md), 1 built of 6 planned
- [Shadow fleet and sanctions](../shadow-fleet-sanctions/README.md), 11 built of 12 planned
- [Damage assessments](../damage-assessments/README.md), 5 built of 5 planned
- [OSINT investigations](../investigations/README.md), 3 built of 4 planned
- [Conflict signals](../signals/README.md), 2 built of 2 planned
- [Reference layers](../reference/README.md), 8 built of 8 planned

See the [catalog README](../README.md) for every collection, every license and every mode.

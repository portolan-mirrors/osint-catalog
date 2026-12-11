# Reference layers

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/reference/catalog.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

No data of its own. This group holds `collection.json`, a README and an AGENTS.md for each upstream catalog this one joins to, found in the [Portolan registry](https://registry.portolan-sdi.org/v0.1/collections.parquet): [Fieldmaps](https://source.coop/fieldmaps/international) admin boundaries for aggregating events by area, [GHSL](https://source.coop/nlebovits/ghsl) population grids for counting people near an event, [WorldPop H3](https://parquetry.geomermaids.com/worldpop/catalog/catalog.json) for joining to the GDELT H3 grid, [Global Energy Monitor](https://data.source.coop/portolan-mirrors/global-energy-monitor-catalog/catalog.json) infrastructure for strikes near power plants and terminals, [Overture](https://nlebovits.github.io/overture-portolan/catalog.json) buildings and places, the full [UNOSAT](https://data.source.coop/portolan-mirrors/unosat/catalog.json) and [FIRMS](https://data.source.coop/portolan-mirrors/firms-catalog/catalog.json) archives the damage and fire slices are drawn from, and the sibling [maritime-data-catalog](https://github.com/portolan-mirrors/maritime-data-catalog) for port and zone geometry. Each entry gives a tested DuckDB recipe for the join rather than a copy of the data. A reader asks this group: which admin area, how many people, and what else is nearby, without this catalog re-mirroring data another Portolan catalog already publishes.

## Collections

| Collection | Source | License | Class | Rows | Docs |
|---|---|---|---|---:|---|
| [Reference: FieldMaps Ukraine (UKR) admin boundaries (ADM1)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/reference/ref-fieldmaps-admin/collection.json) | [FieldMaps: Ukraine (UKR) edge-matched admin boundaries (ADM1-ADM4)](https://data.source.coop/fieldmaps/subnational/iso3/ukr/collection.json) | [Open Data Commons Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/) | `share-alike` | — | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/reference/ref-fieldmaps-admin/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/reference/ref-fieldmaps-admin/AGENTS.md) |

### Planned, not yet built

- `reference/ref-ghsl-population` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)), `reference`, `open`
- `reference/ref-worldpop-h3` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)), `reference`, `open`
- `reference/ref-gem-energy` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)), `reference`, `open`
- `reference/ref-overture` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)), `reference`, `share-alike`
- `reference/ref-unosat` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)), `reference`, `share-alike`
- `reference/ref-firms` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)), `reference`, `open`
- `reference/ref-maritime` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)), `reference`, `share-alike`

Each built collection you can query in place over HTTP has a GeoParquet or COG file, a
PMTiles file for maps, and several map styles. Open one in the
[data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/reference/catalog.json) to see the styles and download the files. A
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
| [Reference: FieldMaps Ukraine (UKR) admin boundaries (ADM1)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/reference/ref-fieldmaps-admin/collection.json) | Reference layers | [Open Data Commons Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/) | `share-alike` |
| `reference/ref-ghsl-population` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) | `open` |
| `reference/ref-worldpop-h3` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) | `open` |
| `reference/ref-gem-energy` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) | `open` |
| `reference/ref-overture` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | [Open Data Commons Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/) | `share-alike` |
| `reference/ref-unosat` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | [CC BY-SA (as the source states it; the archive mixes CC BY-SA, CC BY 4.0 and CC BY IGO 3.0 rows, and always excludes CC BY-NC-SA rows)](https://opendefinition.org/licenses/cc-by-sa/) | `share-alike` |
| `reference/ref-firms` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | [CC0 1.0 Universal (Public Domain Dedication)](https://creativecommons.org/publicdomain/zero/1.0/) | `open` |
| `reference/ref-maritime` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | other | `share-alike` |

## The other groups

- [Conflict events](../conflict-events/README.md), 2 built of 7 planned
- [GDELT event archive](../gdelt/README.md), 0 built of 7 planned
- [Shadow fleet and sanctions](../shadow-fleet-sanctions/README.md), 7 built of 12 planned
- [Damage assessments](../damage-assessments/README.md), 2 built of 5 planned
- [OSINT investigations](../investigations/README.md), 1 built of 4 planned
- [Conflict signals](../signals/README.md), 0 built of 2 planned

See the [catalog README](../README.md) for every collection, every license and every mode.

# GDELT event archive

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/gdelt/catalog.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

The [GDELT Project](https://www.gdeltproject.org/)'s machine-coded event stream, built from news coverage in over 100 languages and updated every 15 minutes. This group holds the full Events 2.0 archive back to 2015, a slice filtered to the CAMEO codes for protest and political violence, an H3 grid aggregate for joining to population data, Mentions records for conflict events, and a slim Global Knowledge Graph (GKG) for the articles behind those events. The full GKG is far larger than this catalog can host and stays `link-only`, with a pointer to GDELT's own BigQuery table. A reader asks this group: how much coverage did an event get, and across how many outlets. GDELT's terms allow redistribution and mirroring with citation, which is why this group can host the full archive rather than only a reference.

## Collections

| Collection | Source | License | Class | Rows | Docs |
|---|---|---|---|---:|---|
| *none built yet* | — | — | — | — | — |

### Planned, not yet built

- `gdelt/gdelt-events` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)), `mirror`, `open`
- `gdelt/gdelt-conflict-events` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)), `mirror`, `open`
- `gdelt/gdelt-event-grid` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)), `mirror`, `open`
- `gdelt/gdelt-mentions` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)), `mirror`, `open`
- `gdelt/gdelt-gkg-conflict` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)), `mirror`, `open`
- `gdelt/gdelt-gkg-locations` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)), `mirror`, `open`
- `gdelt/gdelt-gkg` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)), `link-only`, `open`

Each built collection you can query in place over HTTP has a GeoParquet or COG file, a
PMTiles file for maps, and several map styles. Open one in the
[data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/gdelt/catalog.json) to see the styles and download the files. A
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
| `gdelt/gdelt-events` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | [GDELT terms of use](https://www.gdeltproject.org/about.html) | `open` |
| `gdelt/gdelt-conflict-events` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | [GDELT terms of use](https://www.gdeltproject.org/about.html) | `open` |
| `gdelt/gdelt-event-grid` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | [GDELT terms of use](https://www.gdeltproject.org/about.html) | `open` |
| `gdelt/gdelt-mentions` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | [GDELT terms of use](https://www.gdeltproject.org/about.html) | `open` |
| `gdelt/gdelt-gkg-conflict` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | [GDELT terms of use](https://www.gdeltproject.org/about.html) | `open` |
| `gdelt/gdelt-gkg-locations` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | [GDELT terms of use](https://www.gdeltproject.org/about.html) | `open` |
| `gdelt/gdelt-gkg` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | [GDELT terms of use](https://www.gdeltproject.org/about.html) | `open` |

## The other groups

- [Conflict events](../conflict-events/README.md), 0 built of 7 planned
- [Shadow fleet and sanctions](../shadow-fleet-sanctions/README.md), 5 built of 12 planned
- [Damage assessments](../damage-assessments/README.md), 0 built of 5 planned
- [OSINT investigations](../investigations/README.md), 0 built of 4 planned
- [Frontlines](../frontlines/README.md), 0 built of 2 planned
- [Conflict signals](../signals/README.md), 0 built of 2 planned
- [Reference layers](../reference/README.md), 0 built of 8 planned

See the [catalog README](../README.md) for every collection, every license and every mode.

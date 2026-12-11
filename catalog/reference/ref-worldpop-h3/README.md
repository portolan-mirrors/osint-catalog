# Reference: WorldPop 2025 on H3 (WorldPop R2025A)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/reference/ref-worldpop-h3/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

## What this points at

The [WorldPop H3 mirror](https://parquetry.geomermaids.com/worldpop/catalog/catalog.json)
sums WorldPop's Global2 population estimates (R2025A) onto H3 cells
worldwide: people, age groups and sex, per country and for the world. This
collection carries no data of its own: it names the
[`worldpop_2025`](https://parquetry.geomermaids.com/worldpop/catalog/worldpop_2025/collection.json) collection, and in particular its
per-country file for Ukraine, at H3 resolution 7 (about 5 km2
per cell); the world file is a coarser resolution 5 (about 250 km2).

## What the recipe found

Computing the H3 resolution 7 cell for every
`conflict-events/ucdp-ged` event in Ukraine and joining it to WorldPop's
own `h3` column, in 1.4 seconds:

| H3 cell | Events | Deaths (`best`) | Cell population |
|---|---|---|---|
| `872d607a5ffffff` | 1,660 | 4,254 | 3,487 |
| `871e6a523ffffff` | 1,530 | 173,217 | 4 |
| `872d6021bffffff` | 1,373 | 23,183 | 12,584 |
| `871e4a99effffff` | 1,233 | 2,865 | 18,982 |
| `872d658d4ffffff` | 660 | 1,695 | 49 |
| `872d60712ffffff` | 660 | 15,044 | 2,085 |
| `872d60cccffffff` | 650 | 1,915 | 79 |
| `871e4d06affffff` | 648 | 1,368 | 20,030 |
| `872d62b65ffffff` | 521 | 1,212 | 27,595 |
| `872d6169dffffff` | 460 | 1,081 | 51 |

A dense H3 cell with few events but high population is a candidate
denominator cell: events per capita, not just a raw count.

## Quirks

- The per-country file is H3 resolution 7. The world file
  (not used by this recipe) is resolution 5, a different cell size: do not
  join a resolution-5 world row to a resolution-7 per-country row by
  `h3` text equality, they are different cells covering different areas.
- `h3_latlng_to_cell_string` needs duckdb's **community** `h3` extension
  (`INSTALL h3 FROM community`), not the core `spatial` extension.

## What this must not be used for

This collection carries no incident data of its own. The join above uses
`conflict-events/ucdp-ged`, whose own README states its use restrictions.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`worldpop_2025.parquet`](https://parquetry.geomermaids.com/worldpop/R2025A/2025/country=UKR/worldpop_2025.parquet) | hosted by the upstream catalog |

This collection carries no data of its own (AGENTS.md "Three collection
modes": mode `reference`). The asset above is the upstream's own file, named
here so the collection satisfies rashid PTL-AST-007 honestly rather than by
inventing a local copy. The [agent guide](AGENTS.md) has the tested query
that joins it to this catalog's own collections.

## Source and license

Producer: [WorldPop, University of Southampton](https://www.worldpop.org).
Original source: [WorldPop 2025 on H3 (WorldPop R2025A)](https://parquetry.geomermaids.com/worldpop/catalog/worldpop_2025/collection.json).

Mirrored release: **see collection.json `updated`**.

License: [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). 

Attribution: *WorldPop (www.worldpop.org), Global2 R2025A v1, University of Southampton, CC BY 4.0, doi:10.5258/SOTON/WP00846*

Cite as: *WorldPop 2025 on H3 (WorldPop R2025A).*

This catalog hosts no copy of this data. This collection points at the
upstream and gives a tested query that joins it to this catalog's own
collections; it is not a mirror, a slice or a conversion, so there is no
"changes from the source" to report.
The producer does not endorse this catalog.

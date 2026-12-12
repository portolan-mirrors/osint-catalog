# PRIO-GRID cells

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/priogrid-cells/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [ODC-By 1.0](https://opendatacommons.org/licenses/by/1-0/).

## What a row is

One row per PRIO-GRID cell: a 0.5 x 0.5 decimal degree rectangle, keyed by
`gid`. 259,200 cells cover the whole globe (720 columns x 360 rows), not
only land. This is a join layer: it carries no events, no measurements and
none of PRIO-GRID's own attached variables (see "Where this data comes
from" below). What it is for is giving a real cell polygon to any
collection in this catalog that already carries a PRIO-GRID `priogrid_gid`
column, so that id can be mapped and joined spatially.

## Coverage

| Measure | Value |
|---|---|
| Cells | 259,200 |
| `gid` range | 1 to 259200 |
| `col` range (longitude, west to east) | 1 to 720 |
| `row` range (latitude, south to north) | 1 to 360 |
| `parity` | even (129,600), odd (129,600) |

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Where this data comes from

PRIO's current download page, [prio.org/data/40](https://www.prio.org/data/40),
lists only PRIO-GRID 3.0.0, 3.0.1 and 3.0.2 (Beta). Every one of its 3
download links (`cdn.cloud.prio.org`) redirects to a Microsoft
`login.microsoftonline.com` sign-in: none is downloadable without an
account this catalog does not have.
[grid.prio.org](https://grid.prio.org/), the v2.0 interactive data portal,
is a JavaScript single-page app with no plain static download link an
automated fetch could find.

This collection instead mirrors the real PRIO-GRID v2.0 cell shapefile
that PRIO's own GitHub repository carries, publicly, with no login:
[github.com/prio-data/priogrid](https://github.com/prio-data/priogrid),
`legacy` branch, `Extensions/priogrid_cellshp.zip`. Opening it confirms it
holds the **full** `259,200`-cell global grid (not just the `64,818`
terrestrial cells the [PRIO-GRID v.2.0 Codebook](https://grid.prio.org/extensions/PRIO-GRID-Codebook.pdf) (p.3) says
PRIO's own portal releases), with `gid` 1 to 259200, `col` 1 to 720 and
`row` 1 to 360 -- an exact match for the codebook's documented grid
structure (p.3, 5-6). The full grid is kept rather than filtered to land,
so that a sea or coastal `priogrid_gid` in another collection (for
example a UCDP event coded `where_prec` 7, at sea or in the air) still has
a cell to join against.

## Quirks

- **This is the full grid, not PRIO's own released subset.** PRIO's own
  portal releases only the `64,818` terrestrial cells. This collection keeps
  all 259,200, so every valid PRIO-GRID `gid` (including ocean cells)
  resolves to a polygon here.
- **No PRIO-GRID variable tables.** Land area, accessibility,
  socioeconomic, resource, landuse and climate variables that PRIO-GRID's
  portal normally attaches to a cell are not in this collection: fetching
  them needs the same login-gated portal/API this catalog does not have.
  Join a collection that needs one of those variables to PRIO's own portal
  directly.
- **No temporal extent of its own.** PRIO-GRID's cell structure does not
  change over time (only its attached yearly variable tables would); the
  `temporal` extent above is set to this catalog's earliest conflict-event
  coverage (UCDP GED, 1989) only so the collection has a documented
  interval, not because the grid itself is dated.

## What this must not be used for

This collection holds no events and identifies no person: it is a
reference grid, not a record of anything that happened. Analysis a reader
builds by joining another collection's events to these cells inherits that
collection's own caution: do not use a join through `priogrid_gid` to
target anything or anyone, and treat the joined positions as reported by
their own producer and unverified by this catalog.

## Licence

License: [ODC-By 1.0](https://opendatacommons.org/licenses/by/1-0/).

See the group README for what each licence class means.

## Where to fix the data

An error in this grid's structure (a wrong `gid`, `col` or `row`) belongs
upstream with PRIO, through [github.com/prio-data/priogrid/issues](https://github.com/prio-data/priogrid/issues).
A conversion error in this collection belongs in
[an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this repository.

## Further reading

- [PRIO-GRID v.2.0 Codebook](https://grid.prio.org/extensions/PRIO-GRID-Codebook.pdf)
- [grid.prio.org](https://grid.prio.org/)
- [github.com/prio-data/priogrid](https://github.com/prio-data/priogrid)
- Citation: Tollefsen, Andreas Forø; Håvard Strand & Halvard Buhaug (2012) PRIO-GRID: A Unified Spatial Data Structure, Journal of Peace Research 49(2): 363–374. (researched via search, not read directly on grid.prio.org this pass; confirm on the site's About/Codebook page before publishing)

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`priogrid-cells.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/priogrid-cells/priogrid-cells.parquet) | 3.4 MB |
| PMTiles | [`priogrid-cells.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/priogrid-cells/priogrid-cells.pmtiles) | 9.1 MB |

Row count: 259,200 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Cell grid (default) | A single flat fill over every cell, so the 0.5 degree grid itself is visible. The default: this collection is a join layer, not a reading, so there is no more informative default. |
| Latitude row | Colour by `row`, PRIO-GRID's own row number (1 = southernmost). Shows the grid's latitude structure; carries no PRIO-GRID measurement. |
| Longitude column | Colour by `col`, PRIO-GRID's own column number (1 = westernmost). Shows the grid's longitude structure; carries no PRIO-GRID measurement. |
| Checkerboard | Colour by the derived `parity` column, alternating every cell: the clearest single view of where one 0.5 degree cell ends and the next begins. |

## Source and license

Producer: [Peace Research Institute Oslo (PRIO)](https://www.prio.org/).
Original source: [PRIO-GRID 0.5 degree cells](https://grid.prio.org/).
Original files:

- [PRIO-GRID v2.0 cell shapefile (full global grid)](https://raw.githubusercontent.com/prio-data/priogrid/legacy/Extensions/priogrid_cellshp.zip)

Mirrored release: **2.0 (full global grid, `259,200` cells; join-key geometry only)**.

License: [ODC-By 1.0](https://opendatacommons.org/licenses/by/1-0/). Confirmed 2026-12-11 on github.com/prio-data/priogrid LICENSE.md: the code is MIT, and 'the PRIO-GRID dataset innovations' are ODC-By v.1.0; source variables keep their own licenses. grid.prio.org (the data portal: Map, Download, API, Codebook, Extensions) states no license text itself in the portion read; it is a JS app and did not fully render for an automated fetch, so this is confirmed from the GitHub LICENSE.md, not the portal page directly.

Attribution: *Source: Peace Research Institute Oslo (PRIO), PRIO-GRID, grid.prio.org*

Cite as: *Tollefsen, Andreas Forø; Håvard Strand & Halvard Buhaug (2012) PRIO-GRID: A Unified Spatial Data Structure, Journal of Peace Research 49(2): 363–374. (researched via search, not read directly on grid.prio.org this pass; confirm on the site's About/Codebook page before publishing)*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

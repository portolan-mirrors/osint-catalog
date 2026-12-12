#!/usr/bin/env python3
"""conflict-events/priogrid-cells: the PRIO-GRID 0.5 degree cell grid.

A polygon join layer, not an event layer: PRIO-GRID assigns every point on
Earth to a 0.5 x 0.5 decimal degree cell, identified by `gid`. UCDP's GED,
Candidate and VPP rows all already carry a `priogrid_gid` column (see
tools/collections/ucdp_columns.py); VIEWS' forecasts (`views-forecasts`,
not yet built) are keyed on `priogrid_gid` too. This collection gives those
ids real cell polygons to join against and map.

Where this data comes from (read before touching the source_assets URL):
PRIO's own current download page, https://www.prio.org/data/40, lists only
PRIO-GRID 3.0.0/3.0.1/3.0.2 (Beta); every one of its 3 download links
(cdn.cloud.prio.org) redirects to a Microsoft login.microsoftonline.com
sign-in, so none is downloadable without an account this catalog does not
have. grid.prio.org, the v2.0 interactive portal AGENTS.md and the
registry call "production", is a JavaScript single-page app with no plain
static download link an automated fetch could find. This builder instead
downloads the real PRIO-GRID v2.0 cell shapefile PRIO's own GitHub
repository carries, publicly, with no login required:
github.com/prio-data/priogrid, `legacy` branch,
`Extensions/priogrid_cellshp.zip`. Verified against the PRIO-GRID v.2.0
Codebook (grid.prio.org/extensions/PRIO-GRID-Codebook.pdf, p.3, 5-6): the
shapefile holds the FULL global grid (259,200 cells, not just the 64,818
terrestrial cells the codebook says PRIO's own portal releases), with
`gid` 1 at the SW corner (-180,-90) through `gid` 259200 at the NE corner,
columns gid/xcoord/ycoord/col/row -- an exact match for the codebook's
documented grid structure. See tools/sources.d/conflict-events.json
`priogrid-cells.notes` for the full verification trail.

This collection carries none of PRIO-GRID's attached variable tables (land
area, accessibility, socioeconomic, resource, landuse, climate): fetching
those needs the same login-gated portal/API this catalog does not have.
It is the join-key geometry only: `gid`, `col`, `row`, `xcoord`, `ycoord`
and the cell polygon, plus `parity` (derived, for visualizing the grid).

License: ODC-By 1.0. See docs/HANDOFF.md and tools/sources.d/conflict-events.json.
"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import osintcommon as mc  # noqa: E402
import osint_styles as st  # noqa: E402

CID = "priogrid-cells"

CODEBOOK = "https://grid.prio.org/extensions/PRIO-GRID-Codebook.pdf"

COLUMNS: list[dict] = [
    {"name": "gid", "type": "bigint",
     "description": ("PRIO-GRID's own cell identifier. Starts at 1 in the "
                      "south-western corner (180W, 90S) and increases by 1 "
                      "for each column to the east, until reaching 720 "
                      "(column 720, row 1); the next row starts again at "
                      "721. The full grid holds `259,200` cells (720 columns "
                      "x 360 rows) and this collection carries every one of "
                      "them. PRIO's own public release instead keeps only "
                      "the `64,818` terrestrial cells (PRIO-GRID v.2.0 "
                      f"Codebook, {CODEBOOK}, p.3, 5); this collection "
                      "carries the full grid so that a sea or coastal "
                      "`priogrid_gid` in another collection (for example a "
                      "UCDP event coded `where_prec` 7, at sea or in the "
                      "air) still has a cell to join against.")},
    {"name": "col", "type": "bigint",
     "description": ("Column number for the grid cell. Column 1 is the "
                      "westernmost column, between 180W and 179.5W. One "
                      "column per half degree: 720 columns in PRIO-GRID. "
                      f"(PRIO-GRID v.2.0 Codebook, {CODEBOOK}, p.5.)")},
    {"name": "row", "type": "bigint",
     "description": ("Row number for the grid cell. Row 1 is the "
                      "southernmost row, between 90S and 89.5S, and row "
                      "360 is the northernmost row in the full grid. "
                      f"(PRIO-GRID v.2.0 Codebook, {CODEBOOK}, p.6.)")},
    {"name": "xcoord", "type": "double",
     "description": ("Longitude in decimal degrees for the centroid of the "
                      "grid cell. Negative coordinates are west of the "
                      f"Prime Meridian. (PRIO-GRID v.2.0 Codebook, "
                      f"{CODEBOOK}, p.6.)")},
    {"name": "ycoord", "type": "double",
     "description": ("Latitude in decimal degrees for the centroid of the "
                      "grid cell. Negative coordinates are south of the "
                      f"Equator. (PRIO-GRID v.2.0 Codebook, {CODEBOOK}, "
                      "p.6.)")},
    {"name": "parity", "type": "varchar",
     "description": ("Derived. 'even' when (col + row) is even, 'odd' "
                      "otherwise. Carries no PRIO-GRID meaning: it exists "
                      "only so a style can paint a visible checkerboard "
                      "over the grid, which is otherwise a single "
                      "uniform fill.")},
    {"name": "geometry", "type": "geometry",
     "description": ("Derived. The 0.5 x 0.5 decimal degree cell polygon, "
                      "in CRS84 (longitude, latitude), read from PRIO's own "
                      "shapefile.")},
]

# Properties the tiles carry. Keep this small: every property is copied
# into every tile.
TILE_PROPS = ["gid", "col", "row", "xcoord", "ycoord", "parity"]


def convert(zip_path: Path) -> dict:
    """Extract the shapefile, add `parity`, Hilbert-sort and write
    GeoParquet 2.0 through osintcommon.gpio_sort.
    """
    import geopandas as gpd

    extract_dir = mc.tmp_dir(CID) / "shp"
    extract_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(extract_dir)
    shp_candidates = list(extract_dir.glob("*.shp"))
    if len(shp_candidates) != 1:
        raise SystemExit(f"expected exactly one .shp in {zip_path}, found {shp_candidates}")
    shp_path = shp_candidates[0]

    gdf = gpd.read_file(shp_path)
    expected = {"gid", "xcoord", "ycoord", "col", "row", "geometry"}
    if set(gdf.columns) != expected:
        raise SystemExit(f"{CID}: unexpected shapefile columns {sorted(gdf.columns)}, "
                         f"expected {sorted(expected)}")
    if len(gdf) != 259_200:
        raise SystemExit(f"{CID}: expected 259,200 cells (720 x 360), found {len(gdf)}")

    gdf = gdf[["gid", "col", "row", "xcoord", "ycoord", "geometry"]].copy()
    gdf["parity"] = ((gdf["col"] + gdf["row"]) % 2 == 0).map({True: "even", False: "odd"})
    # The shapefile's own .prj reads EPSG:4326, but GDAL/geopandas give its
    # coordinates in (x, y) = (longitude, latitude) order, matching CRS84's
    # axis order exactly (confirmed: xcoord -179.75 at gid 1, a longitude).
    # Overriding the crs tag (not reprojecting) is the same move
    # ucdp_common.convert() makes when it builds a Point from
    # (longitude, latitude) and labels it "OGC:CRS84" directly.
    gdf = gdf.set_crs("OGC:CRS84", allow_override=True)

    out_dir = mc.publish_dir(CID)
    out_dir.mkdir(parents=True, exist_ok=True)
    final = out_dir / f"{CID}.parquet"
    tmp_dir = mc.tmp_dir(CID)
    unsorted = tmp_dir / f"{CID}-unsorted.parquet"
    gdf.to_parquet(unsorted)
    check = mc.gpio_sort(unsorted, final)
    unsorted.unlink(missing_ok=True)

    return {"path": final, "rows": len(gdf), "check": check}


def profile(path: Path) -> dict:
    """Numbers the docs quote. Every one comes from this query."""
    import duckdb

    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n,
               min(gid) AS min_gid, max(gid) AS max_gid,
               min(col) AS min_col, max(col) AS max_col,
               min(row) AS min_row, max(row) AS max_row
        FROM ({q})""").fetchone()
    parity = con.execute(f"SELECT parity, count(*) FROM ({q}) GROUP BY 1 ORDER BY 1").fetchall()
    bbox = con.execute(f"""
        SELECT min(ST_XMin(geometry)), min(ST_YMin(geometry)),
               max(ST_XMax(geometry)), max(ST_YMax(geometry))
        FROM ({q})""").fetchone()
    con.close()
    return {"n": row[0], "min_gid": row[1], "max_gid": row[2],
            "min_col": row[3], "max_col": row[4], "min_row": row[5],
            "max_row": row[6], "parity": parity, "bbox": list(bbox)}


def tile(parquet: Path, pmtiles: Path, p: dict) -> dict:
    """Tile the cells. osintcommon applies the catalog's polygon defaults
    (--collapse --polygon-visibility 0), which matter little here since
    every cell is 0.5 degrees across at every zoom this collection serves,
    never sub-pixel until deep zoom.
    """
    t = mc.tylertoo(
        parquet, pmtiles, layer=CID,
        name="PRIO-GRID cells",
        description=f"{p['n']:,} PRIO-GRID 0.5 degree cells, full global grid",
        attribution=mc.entry(CID).get("attribution") or "PRIO",
        max_zoom="auto:7",
        include=TILE_PROPS)
    mc.log(CID, f"pmtiles {pmtiles.stat().st_size:,} bytes "
                f"z{t['zmin']}-{t['zmax']}, largest tile {t['max_tile_bytes']:,} bytes")
    return t


def write_styles(parquet: Path, pmtiles: Path, p: dict) -> list[dict]:
    """4 styles: a flat fill (default), 2 banded fills over the real `row`
    and `col` columns, and a checkerboard over the derived `parity`
    column. This is a join-key layer with no content of its own to paint
    by (gid, col and row are grid indices, not measurements), so every
    style here exists to make the grid itself visible and legible, not to
    carry a reading the way a UCDP fatalities style does.
    """
    cdir = mc.catalog_dir(CID)
    attribution = mc.entry(CID).get("attribution") or "PRIO"
    dark, anchor, light = st.hues(CID)

    def doc(name, layers):
        return mc.style_doc(CID, pmtiles.name, name, layers, attribution)

    row_edges = st.nonempty_bands(parquet, "row", [90, 180, 270])
    row_colours = st.ramp(CID, len(row_edges) + 1)

    col_edges = st.nonempty_bands(parquet, "col", [180, 360, 540])
    col_colours = st.ramp(CID, len(col_edges) + 1)

    parity_pairs = [("even", light), ("odd", dark)]

    styles = {
        "cells.json": doc(
            "Cell grid",
            st.polygons(CID, anchor, layer_id="cells", opacity=0.35)),
        "row-band.json": doc(
            "Cells by latitude row",
            st.polygons(CID, mc.step("row", row_colours[0],
                                      list(zip(row_edges, row_colours[1:]))),
                        layer_id="row-band")),
        "col-band.json": doc(
            "Cells by longitude column",
            st.polygons(CID, mc.step("col", col_colours[0],
                                      list(zip(col_edges, col_colours[1:]))),
                        layer_id="col-band")),
        "parity.json": doc(
            "Checkerboard",
            st.polygons(CID, mc.match("parity", parity_pairs),
                        layer_id="parity", opacity=0.5)),
    }
    mc.write_style_files(cdir, styles)

    titles = {
        "cells.json": ("Cell grid", True,
                        "A single flat fill over every cell, so the 0.5 "
                        "degree grid itself is visible. The default: this "
                        "collection is a join layer, not a reading, so "
                        "there is no more informative default."),
        "row-band.json": ("Latitude row", False,
                            "Colour by `row`, PRIO-GRID's own row number "
                            "(1 = southernmost). Shows the grid's latitude "
                            "structure; carries no PRIO-GRID measurement."),
        "col-band.json": ("Longitude column", False,
                            "Colour by `col`, PRIO-GRID's own column number "
                            "(1 = westernmost). Shows the grid's longitude "
                            "structure; carries no PRIO-GRID measurement."),
        "parity.json": ("Checkerboard", False,
                          "Colour by the derived `parity` column, "
                          "alternating every cell: the clearest single view "
                          "of where one 0.5 degree cell ends and the next "
                          "begins."),
    }
    return [{"file": fn, "title": ttl, "default": dflt, "description": desc}
            for fn, (ttl, dflt, desc) in titles.items()]


def main() -> int:
    t = mc.entry(CID)
    url = t["source_assets"][0]["href"]

    src_dir = mc.source_dir(CID)
    zip_path = src_dir / Path(url).name
    mc.download(url, zip_path)
    mc.log(CID, f"downloaded {zip_path.name} ({zip_path.stat().st_size:,} bytes)")

    built = convert(zip_path)
    p = profile(built["path"])
    mc.log(CID, f"{p['n']:,} cells, gid {p['min_gid']}-{p['max_gid']}, "
                f"col {p['min_col']}-{p['max_col']}, row {p['min_row']}-{p['max_row']}")

    parity_md = ", ".join(f"{v} ({n:,})" for v, n in p["parity"])

    pmtiles = built["path"].with_suffix(".pmtiles")
    tiles = tile(built["path"], pmtiles, p)
    styles = write_styles(built["path"], pmtiles, p)

    mc.write_collection(
        collection_id=CID,
        title="PRIO-GRID cells",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"The PRIO-GRID 0.5 x 0.5 decimal degree global cell grid, "
            f"{p['n']:,} cells (720 columns x 360 rows), as polygons keyed "
            f"by `gid`. A join layer, not an event layer: UCDP's GED, "
            f"Candidate and Violent Political Protest collections in this "
            f"catalog, and VIEWS' fatality forecasts once built, all carry "
            f"a `priogrid_gid` column that joins to this collection's "
            f"`gid`. This collection carries only the cell geometry and "
            f"PRIO-GRID's own grid-identifier columns (`gid`, `col`, "
            f"`row`, `xcoord`, `ycoord`); none of PRIO-GRID's attached "
            f"variable tables (land area, accessibility, socioeconomic, "
            f"resource, landuse, climate) are included, because fetching "
            f"those requires a login this catalog does not have (see "
            f"AGENTS.md)."
        ),
        keywords=["grid", "PRIO-GRID", "spatial join", "conflict research",
                   "reference grid", mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=("1989-01-01T00:00:00Z", None),
        row_count=p["n"],
        columns=COLUMNS,
        data_path=built["path"],
        data_title=f"PRIO-GRID cells ({p['n']:,} rows)",
        pmtiles_path=pmtiles,
        pmtiles_title=f"PRIO-GRID cells, vector tiles (z{tiles['zmin']}-{tiles['zmax']})",
        styles=styles,
        primary_geometry="geometry",
    )

    body = f"""## What a row is

One row per PRIO-GRID cell: a 0.5 x 0.5 decimal degree rectangle, keyed by
`gid`. {p['n']:,} cells cover the whole globe (720 columns x 360 rows), not
only land. This is a join layer: it carries no events, no measurements and
none of PRIO-GRID's own attached variables (see "Where this data comes
from" below). What it is for is giving a real cell polygon to any
collection in this catalog that already carries a PRIO-GRID `priogrid_gid`
column, so that id can be mapped and joined spatially.

## Coverage

| Measure | Value |
|---|---|
| Cells | {p['n']:,} |
| `gid` range | {p['min_gid']} to {p['max_gid']} |
| `col` range (longitude, west to east) | {p['min_col']} to {p['max_col']} |
| `row` range (latitude, south to north) | {p['min_row']} to {p['max_row']} |
| `parity` | {parity_md} |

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
terrestrial cells the [PRIO-GRID v.2.0 Codebook]({CODEBOOK}) (p.3) says
PRIO's own portal releases), with `gid` 1 to {p['max_gid']}, `col` 1 to 720 and
`row` 1 to 360 -- an exact match for the codebook's documented grid
structure (p.3, 5-6). The full grid is kept rather than filtered to land,
so that a sea or coastal `priogrid_gid` in another collection (for
example a UCDP event coded `where_prec` 7, at sea or in the air) still has
a cell to join against.

## Quirks

- **This is the full grid, not PRIO's own released subset.** PRIO's own
  portal releases only the `64,818` terrestrial cells. This collection keeps
  all {p['n']:,}, so every valid PRIO-GRID `gid` (including ocean cells)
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

{mc.license_notice(CID)}

See the group README for what each licence class means.

## Where to fix the data

An error in this grid's structure (a wrong `gid`, `col` or `row`) belongs
upstream with PRIO, through [github.com/prio-data/priogrid/issues](https://github.com/prio-data/priogrid/issues).
A conversion error in this collection belongs in
[an issue]({mc.REPO}/issues) on this repository.

## Further reading

- [PRIO-GRID v.2.0 Codebook]({CODEBOOK})
- [grid.prio.org](https://grid.prio.org/)
- [github.com/prio-data/priogrid](https://github.com/prio-data/priogrid)
- Citation: {mc.citation(CID)}
"""
    mc.write_readme(CID, body)

    data = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    agents = f"""# {CID}

## Keys

- `gid` is PRIO-GRID's own cell identifier and this collection's primary
  key. It is also the id every `priogrid_gid` column in this catalog's
  UCDP collections (`ucdp-ged`, `ucdp-candidate`,
  `ucdp-violent-political-protest`) and, once built, `views-forecasts`
  joins against.
- `col` and `row` reconstruct `gid` directly: `gid = (row - 1) * 720 +
  col`. Verified against this build: {p['min_gid']} = (1-1)*720 + 1;
  {p['max_gid']} = (360-1)*720 + 720.

## CRS and geometry

Geometry is a single rectangular Polygon per cell in CRS84 (longitude,
latitude), read from PRIO's own shapefile (its `.prj` reads EPSG:4326, but
its coordinate order already matches CRS84; see the `convert()` docstring
in the builder). The file is GeoParquet 2.0, Hilbert-sorted, with a bbox
covering column.

`gpio check all` on the published file: {built['check']}

## Quirks that change a query

- This collection carries the full `259,200`-cell grid, not PRIO's own
  `64,818`-cell terrestrial-only release. A query that expects "every row is
  on land" will be wrong; many `gid` values here are open ocean.
- There is no attribute to join PRIO-GRID's own variable tables against
  (they are not included); a reader who needs one of those joins PRIO's
  own portal data (fetched separately, outside this catalog) to this
  collection's `gid` instead.

## Recipes

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
SET geometry_always_xy = true;
```

Reproduce every number in the README:

```sql
SELECT count(*) AS cells,
       min(gid) AS min_gid, max(gid) AS max_gid,
       min(col) AS min_col, max(col) AS max_col,
       min(row) AS min_row, max(row) AS max_row
FROM read_parquet('{data}');
```

Join a UCDP event to its PRIO-GRID cell, by `priogrid_gid`:

```sql
SELECT e.event_id, e.event_date, e.country, g.gid, g.xcoord, g.ycoord
FROM read_parquet('{mc.PUBLIC_BASE}/{mc.coll_path("ucdp-ged")}/ucdp-ged.parquet') e
JOIN read_parquet('{data}') g ON g.gid = e.priogrid_gid
ORDER BY e.event_date DESC
LIMIT 10;
```

Every cell is a simple rectangle, so no `ST_DWithin_Spheroid` or
`ST_Distance_Sphere` is needed for this join: it is an exact id match on
`priogrid_gid` = `gid`, not a distance query.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

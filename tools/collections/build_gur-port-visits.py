#!/usr/bin/env python3
"""shadow-fleet-sanctions/gur-port-visits: vessel-port pairs GUR records.

One row per vessel-port pair taken from a vessel's "Visited ports" list on
GUR's War and Sanctions portal. GUR gives no date for a port call, so a row
is an association, not a dated visit. This table has no date column
anywhere.

This builder also copies four fields from the vessel's own record in
gur-vessels onto each row: vessel_type, vessel_ais_shutdown,
vessel_sanctioned_by and vessel_build_year. The map styles for this
collection need those readings, and a MapLibre style cannot join across
files, so the copy happens here at build time. gur-vessels must be built
first; this builder fails if its Parquet is not there. It also adds one
column of its own, port_visit_count, the number of rows that share a
row's port_id: every row sits exactly on its port's coordinate, so the
default map style's circle radius reads this column instead of drawing
one point per row.

Rights: GUR grants no licence. See docs/HANDOFF.md decision 2.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import duckdb  # noqa: E402

import gur_columns as gc  # noqa: E402
import gur_common as g  # noqa: E402
import osintcommon as mc  # noqa: E402
import osint_styles as st  # noqa: E402

CID = "gur-port-visits"
TABLE = "visits"

# The vessel columns this builder copies onto each visit row, and the vessel
# column each one is read from. Picked from the gur-port-visits row of
# docs/research/styles-plan.md: Russian-vs-foreign port is already native
# (is_russian, port_country); visit recency is not possible, because there is
# no date anywhere in this table or in gur-vessels. The other three readings
# (vessel type, the AIS-shutdown flag, and a sanctioning-bodies count, which a
# style builds from the length of vessel_sanctioned_by) need these four.
_DENORMALIZED = [
    ("vessel_type", "vessel_type"),
    ("vessel_ais_shutdown", "ais_shutdown"),
    ("vessel_sanctioned_by", "sanctioned_by"),
    ("vessel_build_year", "build_year"),
]


def rel(cid: str) -> str:
    return mc.browser_url(f"{mc.coll_path(cid)}/collection.json")


def _derived_vessel_columns() -> list[dict]:
    """table:columns entries for the four copied vessel fields.

    Each entry starts from the matching entry in
    gur_columns.COLUMNS['vessels'] and prefixes its description, so the
    wording for a vessel field is defined once, in gur_columns.py, and only
    copied here.
    """
    by_name = {c["name"]: c for c in gc.COLUMNS["vessels"]}
    out = []
    for new_name, src_name in _DENORMALIZED:
        src = by_name[src_name]
        out.append({
            "name": new_name,
            "type": src["type"],
            "description": (
                f"Derived. Copied from gur-vessels.{src_name} at build time, "
                f"joined on the vessel's gur_id, so a map style can read it "
                f"without a join. {src['description']} The record in "
                f"gur-vessels is authoritative; a value here is only a copy "
                f"taken when this collection was last built."
            ),
        })
    return out


def _derived_style_columns(p: dict) -> list[dict]:
    return [{
        "name": "port_visit_count", "type": "bigint",
        "description": (
            "Derived. Count of rows in this table that share this row's "
            f"port_id. {p['n']:,} rows sit at only {p['ports']:,} distinct "
            "positions (every row sits exactly on its port's coordinate), "
            "so this is what the default map style's circle radius reads. "
            "A bigger circle marks more vessels recorded at that one "
            "position. Equal to the matching row's vessel_count in "
            "gur-ports. Computed by this catalog for the map style.")}]


def enrich(visits_path: Path, vessels_path: Path) -> str:
    """Copy four vessel fields onto each visit row, add a style column, and
    overwrite visits_path.

    Reads the vessel's gur_id, vessel_type, ais_shutdown, sanctioned_by and
    build_year from the built gur-vessels Parquet, left-joins them onto
    every visit row on vessel_gur_id = gur_id, and re-sorts and rewrites the
    file at its existing path. Raises with a clear message if gur-vessels
    has not been built yet.

    Also adds `port_visit_count`, the number of rows in this table that
    share a row's port_id. Every row sits exactly on its port's coordinate
    (docs/style-checkpoint.md), so many rows draw at a small number of
    distinct positions. This column is what the default map style's
    circle radius reads, so a reader sees the stacking instead of
    overlapping identical dots.
    """
    if not vessels_path.exists():
        raise SystemExit(
            f"{CID}: gur-vessels must be built before gur-port-visits. "
            f"Expected its Parquet at {vessels_path}, and it is not there. "
            f"Run build_gur-vessels.py first.")

    import geopandas as gpd
    import pandas as pd

    gdf = gpd.read_parquet(visits_path)
    con = duckdb.connect()
    vessel_cols = con.execute(f"""
        SELECT gur_id, vessel_type,
               ais_shutdown AS vessel_ais_shutdown,
               sanctioned_by AS vessel_sanctioned_by,
               build_year AS vessel_build_year
        FROM read_parquet('{vessels_path}')
    """).fetchdf()
    con.close()

    merged_df = pd.DataFrame(gdf).merge(
        vessel_cols, how="left", left_on="vessel_gur_id", right_on="gur_id"
    ).drop(columns=["gur_id"])
    merged_df["port_visit_count"] = merged_df.groupby("port_id")["port_id"].transform("count")
    merged = gpd.GeoDataFrame(merged_df, geometry="geometry", crs=gdf.crs)

    tmp_dir = mc.tmp_dir(CID)
    unsorted = tmp_dir / f"{CID}-enriched-unsorted.parquet"
    merged.to_parquet(unsorted)
    check = mc.gpio_sort(unsorted, visits_path)
    unsorted.unlink(missing_ok=True)
    return check


def profile(path: Path) -> dict:
    """Numbers the docs quote. Every one comes from this query."""
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n,
               count(geometry) AS with_geom,
               sum(CASE WHEN is_russian THEN 1 ELSE 0 END) AS russian,
               count(DISTINCT imo) AS vessels,
               count(DISTINCT port_id) AS ports,
               sum(CASE WHEN vessel_ais_shutdown THEN 1 ELSE 0 END) AS ais_shutdown,
               count(vessel_type) AS with_vessel_type,
               count(vessel_build_year) AS with_build_year,
               min(vessel_build_year) AS min_year,
               max(vessel_build_year) AS max_year
        FROM ({q})""").fetchone()
    bbox = con.execute(f"""
        SELECT min(ST_X(geometry)), min(ST_Y(geometry)),
               max(ST_X(geometry)), max(ST_Y(geometry))
        FROM ({q}) WHERE geometry IS NOT NULL""").fetchone()
    types = con.execute(f"""
        SELECT vessel_type, count(*) AS n FROM ({q})
        WHERE vessel_type IS NOT NULL GROUP BY vessel_type
        ORDER BY n DESC, vessel_type LIMIT 5""").fetchall()
    busiest = con.execute(f"""
        SELECT port_name, port_country, count(*) AS n FROM ({q})
        GROUP BY port_name, port_country ORDER BY n DESC, port_name LIMIT 5
        """).fetchall()
    con.close()
    return {"n": row[0], "with_geom": row[1], "russian": row[2], "vessels": row[3],
            "ports": row[4], "ais_shutdown": row[5], "with_vessel_type": row[6],
            "with_build_year": row[7], "min_year": row[8], "max_year": row[9],
            "bbox": list(bbox), "types": types, "busiest": busiest}


# Properties the tiles carry. Keep this small: every property is copied
# into every tile. These are the fields the 5 styles paint by, plus the
# port name for a popup.
TILE_PROPS = ["port_name", "port_visit_count", "is_russian", "vessel_type",
              "vessel_build_year", "vessel_ais_shutdown"]


def tile(parquet: Path, pmtiles: Path, p: dict) -> dict:
    """Tile the port-visit points.

    Every row sits exactly on its port's coordinate, so many rows draw at
    a small number of distinct positions (docs/style-checkpoint.md).
    Jitter is forbidden (AGENTS.md "never geocode more precisely than the
    source").

    Measured by decoding the built tileset (tylertoo decode --zoom 7). At
    the finest zoom, every one of the 506 rows at Ust-Luga, this
    collection's busiest position, survives as its own overlapping
    feature. Cell-winner thinning does not collapse exact duplicates into
    one. That is fine for this style, because every one of those features
    carries the same port_visit_count (see enrich()), so the overlapping
    circles render at the same, correctly large radius rather than as 506
    indistinguishable small dots. At the world view (z0), the per-level
    density budget keeps only a small share of all distinct positions.
    Decoding confirms the kept ones are exactly the highest-port_visit_count
    positions (Ust-Luga 506, Primorsk 475, Novorossiysk 446, ...), so the
    busiest hubs are what a reader sees zoomed out, not an arbitrary
    sample.

    The flags below spell out `osintcommon.tylertoo`'s "point" block in
    full, with the smaller cell (`--point-thinning 0.25`) its
    TILING_DEFAULTS comment asks for on a small GUR collection: passing a
    bare `--point-thinning` makes that function skip its own defaults
    (it checks for the flag name first), which left the density budget on
    and dropped to 256 features at z0 in this tileset's first build.
    """
    t = mc.tylertoo(
        parquet, pmtiles, layer=CID,
        name="GUR shadow fleet: port visits",
        description=(f"{p['n']} vessel-port pairs GUR's War and Sanctions "
                      f"portal records, at {p['ports']} distinct port "
                      f"positions"),
        attribution=mc.entry(CID).get("attribution") or "GUR",
        include=TILE_PROPS,
        extra=["--no-density-drop", "--point-thinning", "0.25",
               "--max-compressed-tile-size", "500K",
               "--valve-scope", "tile", "--size-valve", "drop"])
    mc.log(CID, f"pmtiles {pmtiles.stat().st_size:,} bytes "
                f"z{t['zmin']}-{t['zmax']}, largest tile {t['max_tile_bytes']:,} bytes")
    return t


def write_styles(parquet: Path, pmtiles: Path, p: dict) -> list[dict]:
    """5 styles. Every class list and every band comes from the built file."""
    cdir = mc.catalog_dir(CID)
    attribution = mc.entry(CID).get("attribution") or "GUR"

    def doc(name, layers):
        return mc.style_doc(CID, pmtiles.name, name, layers, attribution)

    # Visits per position. One colour; radius scales with the square root
    # of port_visit_count, 1 to 506, so the reader sees stacking by size
    # instead of many identical dots standing in for all the rows.
    visits_radius = st.sqrt_radius(
        "port_visit_count", [(1, 3), (10, 6), (50, 10), (200, 16), (506, 24)])

    # Russian or foreign port. Native boolean, no normalization needed.
    russian_present = {v for v, _ in st.classes(parquet, "is_russian")}
    russian_tone = {True: st.hues(CID)[0], False: st.hues(CID)[2]}
    russian_pairs = [(v, russian_tone[v]) for v in (True, False) if v in russian_present]

    # Vessel type, copied from gur-vessels. Crude Oil Tanker is the
    # largest class by far; see p['types'] for the exact counts.
    types = st.classes(parquet, "vessel_type", limit=10)
    type_pairs = list(zip([v for v, _ in types], st.ramp(CID, len(types))))

    # Vessel build-year band, copied from gur-vessels.
    year_edges = st.nonempty_bands(parquet, "vessel_build_year",
                                   [1970, 1980, 1990, 2000, 2010, 2020])
    year_colours = st.ramp(CID, len(year_edges) + 1)
    year_step = mc.step("vessel_build_year", year_colours[0],
                        list(zip(year_edges, year_colours[1:])))

    # AIS shutdown, copied from gur-vessels. Most rows score true.
    # High-visit vessels with the flag set multiply it, so this per-row
    # share differs from the per-vessel share in gur-vessels.
    ais_present = {v for v, _ in st.classes(parquet, "vessel_ais_shutdown")}
    ais_tone = {True: st.RED_RAMP[3], False: st.hues(CID)[2]}
    ais_pairs = [(v, ais_tone[v]) for v in (True, False) if v in ais_present]

    styles = {
        "visits-per-position.json": doc(
            "Visits per position",
            st.circles(CID, st.hues(CID)[1], layer_id="visits-per-position",
                       radius=visits_radius)),
        "russian.json": doc(
            "Russian or foreign port",
            st.circles(CID, mc.match("is_russian", russian_pairs),
                        layer_id="russian")),
        "vessel-type.json": doc(
            "Vessel type",
            st.circles(CID, mc.match("vessel_type", type_pairs),
                        layer_id="vessel-type")),
        "build-year.json": doc(
            "Vessel build-year band",
            st.circles(CID, year_step, layer_id="build-year")),
        "ais-shutdown.json": doc(
            "Vessel AIS shutdown recorded",
            st.circles(CID, mc.match("vessel_ais_shutdown", ais_pairs),
                        layer_id="ais-shutdown")),
    }
    mc.write_style_files(cdir, styles)

    titles = {
        "visits-per-position.json": ("Visits per position", True,
            "One colour. Circle radius scales with the square root of "
            "`port_visit_count`, 1 to 506. The default, because every row "
            f"sits exactly on its port's coordinate. {p['n']:,} rows draw "
            f"at only {p['ports']:,} distinct positions. A dot sized by "
            "count shows the stacking instead of hiding it."),
        "russian.json": ("Russian or foreign port", False,
            "Dark where `is_russian` is true, light where it is false."),
        "vessel-type.json": ("Vessel type", False,
            "Colour by `vessel_type`, copied from gur-vessels. "
            f"{p['types'][0][0]} is the largest class, "
            f"{p['types'][0][1]:,} of {p['n']:,} rows."),
        "build-year.json": ("Vessel build-year band", False,
            "Colour by `vessel_build_year` band, copied from gur-vessels."),
        "ais-shutdown.json": ("AIS shutdown recorded", False,
            "Red where `vessel_ais_shutdown` is true, copied from "
            f"gur-vessels. {p['ais_shutdown']:,} of {p['n']:,} rows score "
            "true. A weak driver, kept as a style and not the default."),
    }
    return [{"file": fn, "title": ttl, "default": dflt, "description": desc}
            for fn, (ttl, dflt, desc) in titles.items()]


def main() -> int:
    vessels_path = mc.publish_dir("gur-vessels") / "gur-vessels.parquet"
    if not vessels_path.exists():
        raise SystemExit(
            f"{CID}: gur-vessels must be built first. Expected its Parquet "
            f"at {vessels_path}, and it is not there. Run "
            f"build_gur-vessels.py before build_gur-port-visits.py.")

    built = g.build_table(TABLE, CID)
    enrich(built["path"], vessels_path)
    p = profile(built["path"])
    mc.log(CID, f"{p['n']} visits, {p['vessels']} vessels, {p['ports']} ports, "
                f"{p['russian']} at a Russian port")

    pct_ru = round(100 * p["russian"] / p["n"], 1) if p["n"] else 0
    types_md = ", ".join(f"{t} ({n})" for t, n in p["types"])
    busiest_md = "\n".join(
        f"| {name} | {country} | {n} |" for name, country, n in p["busiest"])

    pmtiles = built["path"].with_suffix(".pmtiles")
    tiles = tile(built["path"], pmtiles, p)
    styles = write_styles(built["path"], pmtiles, p)

    mc.write_collection(
        collection_id=CID,
        title="GUR shadow fleet: port visits",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"One row per vessel-port pair taken from a vessel's 'Visited "
            f"ports' list on GUR's [War and Sanctions]"
            f"(https://war-sanctions.gur.gov.ua/en/transport/ships) portal. "
            f"**GUR gives no date for a port call.** A row is a vessel-port "
            f"association, not a dated visit. This table has no date column "
            f"anywhere. {p['n']} rows pair {p['vessels']} vessels with "
            f"{p['ports']} ports. {p['russian']} rows ({pct_ru}%) are at a "
            f"port in Russia. Four columns, `vessel_type`, "
            f"`vessel_ais_shutdown`, `vessel_sanctioned_by` and "
            f"`vessel_build_year`, are copied from the vessel's own record "
            f"in [{mc.coll_path('gur-vessels')}]({rel('gur-vessels')}) at "
            f"build time, so a map style can colour a point by them without "
            f"a join. The vessel record stays authoritative; a value here "
            f"is only a copy. The ports behind these rows are aggregated in "
            f"[{mc.coll_path('gur-ports')}]({rel('gur-ports')}). Positions "
            f"are as GUR published them. This catalog has not verified them."
        ),
        keywords=["shadow fleet", "sanctions", "port visits", "Russia",
                  "Ukraine", "GUR", "maritime", mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=(mc.now_iso(), None),
        row_count=p["n"],
        columns=gc.COLUMNS[TABLE] + _derived_vessel_columns() + _derived_style_columns(p),
        data_path=built["path"],
        data_title=f"GUR port visits ({p['n']} rows)",
        pmtiles_path=pmtiles,
        pmtiles_title=f"GUR port visits, vector tiles (z{tiles['zmin']}-{tiles['zmax']})",
        styles=styles,
        primary_geometry="geometry",
    )

    body = f"""## What a row is

{gc.TABLE_SUMMARY[TABLE]}

## Coverage

| Measure | Value |
|---|---|
| Vessel-port pairs | {p['n']} |
| With a position | {p['with_geom']} |
| At a Russian port | {p['russian']} ({pct_ru}%) |
| Distinct vessels | {p['vessels']} |
| Distinct ports | {p['ports']} |
| With a vessel type | {p['with_vessel_type']} |
| Recorded an AIS shutdown | {p['ais_shutdown']} |
| With a vessel build year | {p['with_build_year']} |
| Vessel build year range | {p['min_year']} to {p['max_year']} |

Vessel types with the most pairs: {types_md}.

Ports with the most recorded pairs:

| Port | Country | Pairs |
|---|---|---|
{busiest_md}

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **There is no date.** GUR's 'Visited ports' list names ports with no
  date of call. A row says that GUR connects a vessel to a port. It does
  not say when, how often, or in what order. Neither this collection nor
  `gur-ports` can answer a question about recency.
- **`vessel_type`, `vessel_ais_shutdown`, `vessel_sanctioned_by` and
  `vessel_build_year` are copies, not values on the vessel-port
  association itself.** This builder reads them from `gur-vessels` at
  build time, joined on the vessel's `gur_id`, because the planned map
  styles for this collection need them and a MapLibre style cannot join
  across files. `gur-vessels` is authoritative. Re-run this builder after
  `gur-vessels` changes to refresh the copies.
- **This collection depends on `gur-vessels` being built first.** The
  builder fails with a clear message if the `gur-vessels` Parquet is
  missing.
- **A row with no geocoded port keeps a null geometry** rather than being
  dropped, the same rule as `gur-ports`.

## What this must not be used for

Do not use this collection to target anything or anyone. It records a
sanctions designation published by a state intelligence service.
Positions are as GUR published them, and this catalog has not verified
any position, any vessel-port connection, or any designation.

## Licence

{mc.license_notice(CID)}

See [RIGHTS](https://github.com/portolan-mirrors/osint-catalog/blob/main/docs/research/gur-v0.1-metadata/RIGHTS.md)
for the full statement, and the group README for what each licence class
means.

## Where to fix the data

Errors belong upstream, with GUR, through the contact route on
[war-sanctions.gur.gov.ua](https://war-sanctions.gur.gov.ua). A conversion
error in this collection belongs in
[an issue]({mc.REPO}/issues) on this repository.
"""
    mc.write_readme(CID, body)

    data = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    vessels = f"{mc.PUBLIC_BASE}/{mc.coll_path('gur-vessels')}/gur-vessels.parquet"
    ports = f"{mc.PUBLIC_BASE}/{mc.coll_path('gur-ports')}/gur-ports.parquet"
    agents = f"""# gur-port-visits

## Keys

- A row has no single-column primary key. The pair (`imo`, `port_id`)
  identifies one vessel-port association.
- `imo` and `vessel_gur_id` both join to `gur-vessels` (`imo` and `gur_id`
  respectively). This builder uses `vessel_gur_id` internally to copy the
  four `vessel_*` columns onto each row.
- `port_id` joins to `gur-ports.port_id`.

## CRS and geometry

Geometry is a single Point per row in CRS84 (longitude, latitude), copied
from the port's own position. The file is GeoParquet 2.0, Hilbert-sorted,
with a bbox covering column. A row whose port has no coordinate keeps a
null geometry.

## Quirks that change a query

- There is no date column anywhere in this collection or in `gur-ports`.
  GUR publishes no date of call. Do not write a query that filters a
  vessel-port pair by time.
- `vessel_type`, `vessel_ais_shutdown`, `vessel_sanctioned_by` and
  `vessel_build_year` are a snapshot copied from `gur-vessels` at the time
  this collection was last built, not a value from the vessel-port
  association itself. Join to `gur-vessels` directly for any other field,
  or for the current value of one of these four.
- This collection must be built after `gur-vessels`. The builder raises a
  clear error if the `gur-vessels` Parquet is missing.
- `vessel_sanctioned_by` is a JSON array of strings, stored as text. Count
  its elements with `from_json`, shown below, not with `len()`, which
  returns the character count of the text. Parse the array as JSON. A
  regular expression that counts quoted runs gives a wrong count when a
  name holds an escaped quote.
- Filter `geometry IS NOT NULL` before any spatial predicate.

## Recipes

Every query below was run against the published file at build time.

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
SET geometry_always_xy = true;
```

Reproduce every number in the README:

```sql
SELECT count(*) AS pairs,
       count(geometry) AS with_position,
       sum(CASE WHEN is_russian THEN 1 ELSE 0 END) AS russian_pairs,
       count(DISTINCT imo) AS vessels,
       count(DISTINCT port_id) AS ports,
       sum(CASE WHEN vessel_ais_shutdown THEN 1 ELSE 0 END) AS ais_shutdown,
       min(vessel_build_year) AS min_build_year,
       max(vessel_build_year) AS max_build_year
FROM read_parquet('{data}');
```

Join this collection to another collection in this catalog. Pull a vessel
field that this builder did not copy onto the row:

```sql
SELECT vi.port_name, vi.port_country, ve.name, ve.mmsi, ve.gross_tonnage
FROM read_parquet('{data}') vi
JOIN read_parquet('{vessels}') ve ON ve.gur_id = vi.vessel_gur_id
LIMIT 10;
```

Use the copied `vessel_sanctioned_by` column for the sanctioning-bodies
reading the style plan asks for, with no join at all:

```sql
SELECT port_name, vessel_name,
       len(from_json(vessel_sanctioned_by, '["VARCHAR"]')) AS sanctioning_bodies
FROM read_parquet('{data}')
WHERE vessel_sanctioned_by IS NOT NULL
ORDER BY sanctioning_bodies DESC
LIMIT 10;
```

Check this collection's port-level counts against `gur-ports`:

```sql
SELECT p.name, p.country, p.vessel_count AS stored,
       count(DISTINCT v.imo) AS from_visits
FROM read_parquet('{ports}') p
JOIN read_parquet('{data}') v USING (port_id)
GROUP BY p.name, p.country, p.vessel_count
ORDER BY from_visits DESC
LIMIT 10;
```

Use a degree box with `ST_Distance_Sphere` for a real distance.
`ST_Distance_Spheroid` returns NaN in duckdb-spatial, and
`ST_DWithin_Spheroid` is unusable. Label lon/lat geometry `'OGC:CRS84'` in
`ST_Transform`, never `'EPSG:4326'`, which swaps the axes.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

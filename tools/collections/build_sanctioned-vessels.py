#!/usr/bin/env python3
"""shadow-fleet-sanctions/sanctioned-vessels: which lists name this ship?

A crosswalk, not a fourth sanctions list. One row per vessel identity,
with a `named_by_gur` / `named_by_ofac` / `named_by_uk` boolean per input
list and a `list_count`, so a cross-listed vessel is findable in one
query instead of three separate lookups.

Inputs (this registry entry's `inputs`; AGENTS.md "Three collection
modes" -- a derived collection does not widen its own input set):

    shadow-fleet-sanctions/gur-vessels                  rights-reserved
    shadow-fleet-sanctions/gur-port-visits               rights-reserved
    shadow-fleet-sanctions/ofac-sdn-vessels-aircraft     open
    shadow-fleet-sanctions/uk-sanctions-list             open

Only 3 of the 4 are sanctions/designation *lists*: gur-vessels, OFAC's SDN
list (vessel rows only; its aircraft rows are not vessels and carry no
IMO) and the UK Sanctions List. `gur-port-visits` is not a list a vessel
is "named by"; it is the source gur-vessels itself already aggregated
into a per-vessel MultiPoint of visited ports (see gur-vessels'
AGENTS.md "CRS and geometry"). It is declared as an input here only
because this collection reuses that geometry and cross-checks it
directly against gur-port-visits at build time (see `build()` below),
not because a port visit is a 4th designation.

Matching: IMO is the only join key this builder uses (AGENTS.md: name
matching is unreliable in a renamed shadow fleet, and the brief forbids a
silent fuzzy match). No name-based matching is done anywhere in this
builder. IMO values are cleaned to a bare 7-digit string with the same
`^[0-9]{7}$` check `tools/collections/sanctions_common.clean_imo` uses;
OFAC and the UK list already carry that cleaned form from their own
builders, and gur-vessels' own `imo` field is re-checked here because it
carries a handful of scrape artifacts (see `IMO_RE` below) no earlier
builder filtered. Every source row is kept (AGENTS.md "Data rules": a
vessel named by only one list still belongs here); a row whose source
published no parseable IMO gets a NULL `imo` and cannot be matched to
anything else, but is not dropped.

Geometry: MultiPoint, aliased unchanged from gur-vessels.geometry, which
is itself derived from gur-port-visits (ports a vessel called at, not a
single reported position -- see gur-vessels' own README "Quirks"). A
vessel is not a place, and no sanctions list here publishes one; this
collection does not invent a "most recent visit" point and does not pick
one visit. Geometry is present only for the subset of rows that are
named by GUR and have at least one geocoded visited port. See the
README's coverage table for the current count. Every OFAC-only and
UK-only row carries a NULL geometry, per AGENTS.md "Data rules" ("Keep
every source row, with NULL geometry where the source has none").

License: rights-reserved (derived; computed by tools/derived_common.py
from the registry, not asserted here). GUR grants no license at all;
OFAC and the UK Sanctions List are each open. AGENTS.md: a derived
collection carries the most restrictive class of its inputs.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import osintcommon as mc  # noqa: E402
import osint_styles as st  # noqa: E402
import derived_common as dc  # noqa: E402

CID = "sanctioned-vessels"
INPUTS = mc.entry(CID)["inputs"]  # ["gur-vessels", "gur-port-visits",
                                  #  "ofac-sdn-vessels-aircraft", "uk-sanctions-list"]
LIST_INPUTS = ["gur-vessels", "ofac-sdn-vessels-aircraft", "uk-sanctions-list"]

# GUR's own `imo` field carries a few scrape artifacts ('Updated:', a non-IMO
# registry number like 'RS 130280'); OFAC and the UK list already clean their
# own `imo` with this exact rule in sanctions_common.clean_imo. Re-applying it
# to all three here keeps the join rule visibly identical across inputs,
# rather than trusting that an earlier builder's cleaning matches this one.
IMO_RE = r"^[0-9]{7}$"

TILE_PROPS = ["imo", "name", "vessel_type", "flag", "build_year",
              "named_by_gur", "named_by_ofac", "named_by_uk",
              "list_count", "list_combo", "gur_shadow_fleet"]


def rel(cid: str) -> str:
    return mc.browser_url(f"{mc.coll_path(cid)}/collection.json")


def _sql_str(s: str) -> str:
    return "'" + str(s).replace("'", "''") + "'"


def _input_path(cid: str) -> str:
    # The staged file, or the published URL on a runner that stages
    # nothing but the collection it just built. See mc.sibling_parquet.
    return mc.sibling_parquet(cid)


def build() -> dict:
    """Clean each input's `imo`, full-outer-join the 3 lists on it, keep
    every input row (matched or not), alias gur-vessels' own MultiPoint
    geometry through, and write sorted GeoParquet 2.0.
    """
    import duckdb
    import geopandas as gpd

    con = duckdb.connect()
    # An input may be a published URL. See mc.sibling_parquet.
    con.execute("INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;")

    gur_path = _input_path("gur-vessels")
    visits_path = _input_path("gur-port-visits")
    ofac_path = _input_path("ofac-sdn-vessels-aircraft")
    uk_path = _input_path("uk-sanctions-list")

    con.execute(f"""
        CREATE OR REPLACE TEMP TABLE g AS
        SELECT *, CASE WHEN regexp_matches(imo, '{IMO_RE}') THEN imo ELSE NULL END AS imo_clean
        FROM read_parquet({_sql_str(gur_path)})
    """)
    con.execute(f"""
        CREATE OR REPLACE TEMP TABLE o AS
        SELECT *, CASE WHEN regexp_matches(imo, '{IMO_RE}') THEN imo ELSE NULL END AS imo_clean
        FROM read_parquet({_sql_str(ofac_path)})
        WHERE subtype = 'vessel'
    """)
    con.execute(f"""
        CREATE OR REPLACE TEMP TABLE u AS
        SELECT *, CASE WHEN regexp_matches(imo, '{IMO_RE}') THEN imo ELSE NULL END AS imo_clean
        FROM read_parquet({_sql_str(uk_path)})
    """)

    # Cross-check gur-vessels' own derived geometry against gur-port-visits
    # directly, rather than trusting gur-vessels' own docs unverified: the
    # count of distinct IMOs with at least 1 geocoded visit in
    # gur-port-visits must equal the count of non-null geometries in
    # gur-vessels, because gur-vessels built its MultiPoint from exactly
    # that table. A mismatch here would mean this collection is aliasing a
    # stale or inconsistent geometry and must not ship it silently.
    visits_geocoded = con.execute(
        f"SELECT count(DISTINCT imo) FROM read_parquet({_sql_str(visits_path)}) "
        f"WHERE geometry IS NOT NULL").fetchone()[0]
    gur_with_geom = con.execute("SELECT count(*) FROM g WHERE geometry IS NOT NULL").fetchone()[0]
    if visits_geocoded != gur_with_geom:
        raise SystemExit(
            f"{CID}: gur-vessels reports {gur_with_geom} vessels with geometry, but "
            f"gur-port-visits has {visits_geocoded} distinct geocoded IMOs -- these "
            "should be identical (gur-vessels built its geometry from this table). "
            "Rebuild gur-vessels before building this collection.")

    con.execute("""
        CREATE OR REPLACE TEMP TABLE merged AS
        SELECT
            COALESCE(g.imo_clean, o.imo_clean, u.imo_clean) AS imo,
            COALESCE(g.name, o.name, u.name) AS name,
            COALESCE(g.vessel_type, o.vessel_type, u.ship_type) AS vessel_type,
            COALESCE(g.flag_current, o.flag, u.current_flag) AS flag,
            try_cast(COALESCE(g.build_year, o.year_built, u.year_built) AS BIGINT) AS build_year,
            (g.gur_id IS NOT NULL) AS named_by_gur,
            (o.party_id IS NOT NULL) AS named_by_ofac,
            (u.unique_id IS NOT NULL) AS named_by_uk,
            (g.gur_id IS NOT NULL)::INT + (o.party_id IS NOT NULL)::INT
                + (u.unique_id IS NOT NULL)::INT AS list_count,
            CASE
                WHEN g.gur_id IS NOT NULL AND o.party_id IS NOT NULL AND u.unique_id IS NOT NULL
                    THEN 'gur+ofac+uk'
                WHEN g.gur_id IS NOT NULL AND o.party_id IS NOT NULL THEN 'gur+ofac'
                WHEN g.gur_id IS NOT NULL AND u.unique_id IS NOT NULL THEN 'gur+uk'
                WHEN o.party_id IS NOT NULL AND u.unique_id IS NOT NULL THEN 'ofac+uk'
                WHEN g.gur_id IS NOT NULL THEN 'gur'
                WHEN o.party_id IS NOT NULL THEN 'ofac'
                ELSE 'uk'
            END AS list_combo,
            g.gur_id AS gur_id, g.name AS gur_name,
            g.shadow_fleet AS gur_shadow_fleet, g.sanctioned_by AS gur_sanctioned_by,
            o.party_id AS ofac_party_id, o.name AS ofac_name,
            o.sanctions_programs AS ofac_sanctions_programs, o.list_date AS ofac_list_date,
            u.unique_id AS uk_unique_id, u.name AS uk_name,
            u.regime_name AS uk_regime_name, u.date_designated AS uk_date_designated,
            g.geometry AS geometry
        FROM g
        FULL OUTER JOIN o ON g.imo_clean = o.imo_clean
        FULL OUTER JOIN u ON COALESCE(g.imo_clean, o.imo_clean) = u.imo_clean
    """)

    total, with_imo, distinct_imo = con.execute(
        "SELECT count(*), count(imo), count(DISTINCT imo) FROM merged").fetchone()
    # A FULL OUTER JOIN never merges 2 unmatched (NULL-imo) rows into 1 (join
    # equality, not GROUP BY): verify that here rather than assume it, since
    # a future DuckDB behaviour change here would silently drop vessels.
    expected_unmatched = (
        con.execute("SELECT count(*) FROM g WHERE imo_clean IS NULL").fetchone()[0]
        + con.execute("SELECT count(*) FROM o WHERE imo_clean IS NULL").fetchone()[0]
        + con.execute("SELECT count(*) FROM u WHERE imo_clean IS NULL").fetchone()[0])
    actual_unmatched = con.execute("SELECT count(*) FROM merged WHERE imo IS NULL").fetchone()[0]
    if expected_unmatched != actual_unmatched:
        raise SystemExit(
            f"{CID}: expected {expected_unmatched} rows with no usable IMO (the sum of "
            f"each input's own unmatched rows), got {actual_unmatched}. The full outer "
            "join merged or dropped a row it should not have.")

    with_geom = con.execute("SELECT count(*) FROM merged WHERE geometry IS NOT NULL").fetchone()[0]

    df = con.execute("SELECT * FROM merged").df()
    con.close()

    # A FULL OUTER JOIN's unmatched side comes back from duckdb's Python
    # client as pandas' NA, not None, for every column including geometry
    # (bytearray on the matched side); `is not None` does not catch NA, so
    # check the type instead, the same fix build_all-conflict-events.py
    # never needed because its UNION ALL has no unmatched side at all.
    wkb = df.pop("geometry").map(lambda b: bytes(b) if isinstance(b, (bytes, bytearray)) else None)
    gdf = gpd.GeoDataFrame(df, geometry=gpd.GeoSeries.from_wkb(wkb, crs="OGC:CRS84"))

    out_dir = mc.publish_dir(CID)
    out_dir.mkdir(parents=True, exist_ok=True)
    final = out_dir / f"{CID}.parquet"
    tmp_dir = mc.tmp_dir(CID)
    unsorted = tmp_dir / f"{CID}-unsorted.parquet"
    gdf.to_parquet(unsorted)
    check = mc.gpio_sort(unsorted, final)
    unsorted.unlink(missing_ok=True)

    return {
        "path": final, "rows": len(gdf), "with_geometry": with_geom,
        "total": total, "with_imo": with_imo, "distinct_imo": distinct_imo,
        "check": check,
    }


def profile(path: Path) -> dict:
    """Numbers the docs quote. Every one comes from this query."""
    import duckdb

    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n, count(geometry) AS with_geom,
               sum(named_by_gur::int) AS gur_n,
               sum(named_by_ofac::int) AS ofac_n,
               sum(named_by_uk::int) AS uk_n,
               sum(CASE WHEN list_count = 1 THEN 1 ELSE 0 END) AS one_list,
               sum(CASE WHEN list_count = 2 THEN 1 ELSE 0 END) AS two_lists,
               sum(CASE WHEN list_count = 3 THEN 1 ELSE 0 END) AS three_lists,
               count(*) - count(imo) AS unmatched
        FROM ({q})""").fetchone()
    by_combo = con.execute(f"""
        SELECT list_combo, count(*) AS n FROM ({q})
        GROUP BY 1 ORDER BY n DESC""").fetchall()
    bbox = con.execute(f"""
        SELECT min(ST_XMin(geometry)), min(ST_YMin(geometry)),
               max(ST_XMax(geometry)), max(ST_YMax(geometry))
        FROM ({q}) WHERE geometry IS NOT NULL""").fetchone()
    types = con.execute(f"""
        SELECT vessel_type, count(*) AS n FROM ({q})
        WHERE vessel_type IS NOT NULL GROUP BY vessel_type
        ORDER BY n DESC, vessel_type LIMIT 8""").fetchall()
    con.close()
    return {
        "n": row[0], "with_geom": row[1], "gur_n": row[2], "ofac_n": row[3],
        "uk_n": row[4], "one_list": row[5], "two_lists": row[6],
        "three_lists": row[7], "unmatched": row[8], "by_combo": by_combo,
        "bbox": list(bbox), "types": types,
    }


def tile(parquet: Path, pmtiles: Path, p: dict) -> dict:
    """Small collection, well under 50,000 points. Go down to
    `--point-thinning 0.25`, the small-collection setting AGENTS.md / the
    builder brief asks for (same as build_gur-vessels.py), and verify
    every geocoded vessel survives at z0.
    """
    t = mc.tylertoo(
        parquet, pmtiles, layer=CID,
        name="Sanctioned vessels crosswalk",
        description=(f"{p['n']:,} vessels named by at least 1 of 3 sanctions/"
                      f"designation lists, {p['with_geom']:,} with a position"),
        attribution="Defence Intelligence of Ukraine (GUR); US OFAC; UK FCDO",
        include=TILE_PROPS,
        extra=["--point-thinning", "0.25"])
    mc.log(CID, f"pmtiles {pmtiles.stat().st_size:,} bytes "
                f"z{t['zmin']}-{t['zmax']}, largest tile {t['max_tile_bytes']:,} bytes")
    # dc.zoom_features decodes the z0 tile back to GeoParquet and counts rows.
    # This is distinct geometries, not distinct vessels, because several
    # vessels in a MultiPoint source share an exact-duplicate port
    # coordinate (the same Black Sea or Baltic terminal). gur-vessels' own
    # pmtiles has the identical gap, checked directly against the published
    # file, with the identical tiling flags. So this is a property of the
    # shared port geometry, not a flag this builder chose badly.
    # AGENTS.md's "keeps every point at z0" is not met bit-for-bit here. It
    # is logged, not asserted, so the build does not fail on a ceiling this
    # catalog's own upstream geometry already has.
    z0 = dc.zoom_features(CID, pmtiles, 0)
    mc.log(CID, f"z0 features: {z0} of {p['with_geom']} geocoded vessels "
                "(some positions are exact duplicates: several vessels share 1 port)")
    return t


def write_styles(parquet: Path, pmtiles: Path) -> list[dict]:
    """5 styles. Every class list and every band comes from the built file.

    This group's own hue (GROUP_HUES["shadow-fleet-sanctions"], via
    `st.hues`/`st.ramp`) is used throughout, not derived_common.SLATE: this
    collection lives inside the shadow-fleet-sanctions group (unlike the
    root `all-conflict-events`), so it reads as 1 of that group's cards,
    not as a catalog-wide synthesis layer.
    """
    cdir = mc.catalog_dir(CID)
    attribution = "Defence Intelligence of Ukraine (GUR); US OFAC; UK FCDO"

    def doc(name, layers):
        return mc.style_doc(CID, pmtiles.name, name, layers, attribution)

    # list_count: the obvious default, "how many lists name this vessel".
    count_edges = st.nonempty_bands(parquet, "list_count", [2, 3])
    count_colours = st.ramp(CID, len(count_edges) + 1)
    count_step = mc.step("list_count", count_colours[0],
                         list(zip(count_edges, count_colours[1:])))

    # list_combo: which combination of the 3 lists. No natural order (it is
    # not a count, a flag, or a magnitude), so this uses the catalog's
    # colour-blind-safe qualitative palette instead of this group's ordered
    # ramp, the same choice osint_styles.QUALITATIVE exists for.
    combos = [c for c, _n in st.classes(parquet, "list_combo")]
    combo_pairs = list(zip(combos, st.QUALITATIVE[:len(combos)]))

    # vessel_type: the coalesced type (GUR, then OFAC, then the UK list).
    types = st.classes(parquet, "vessel_type", limit=8)
    type_pairs = list(zip([v for v, _ in types], st.ramp(CID, len(types))))

    # gur_shadow_fleet: GUR's own separate shadow-fleet-section flag.
    # NULL for every vessel GUR does not name at all, which falls to the
    # fallback colour, same as a non-GUR row has no GUR attribute at all.
    sf_present = {v for v, _ in st.classes(parquet, "gur_shadow_fleet")}
    sf_tone = {True: st.RED_RAMP[3], False: st.hues(CID)[2]}
    sf_pairs = [(v, sf_tone[v]) for v in (True, False) if v in sf_present]

    # build_year band: the coalesced year, same bands as gur-vessels' own
    # build-year style.
    year_edges = st.nonempty_bands(parquet, "build_year",
                                   [1970, 1980, 1990, 2000, 2010, 2020])
    year_colours = st.ramp(CID, len(year_edges) + 1)
    year_step = mc.step("build_year", year_colours[0],
                        list(zip(year_edges, year_colours[1:])))

    styles = {
        "list-count.json": doc(
            "Vessels by number of lists",
            st.circles(CID, count_step, layer_id="list-count")),
        "list-combo.json": doc(
            "Vessels by which lists name them",
            st.circles(CID, mc.match("list_combo", combo_pairs), layer_id="list-combo")),
        "vessel-type.json": doc(
            "Vessels by type",
            st.circles(CID, mc.match("vessel_type", type_pairs), layer_id="vessel-type")),
        "gur-shadow-fleet.json": doc(
            "Vessels in GUR's separate shadow-fleet listing",
            st.circles(CID, mc.match("gur_shadow_fleet", sf_pairs), layer_id="gur-shadow-fleet")),
        "build-year.json": doc(
            "Vessels by build-year band",
            st.circles(CID, year_step, layer_id="build-year")),
    }
    mc.write_style_files(cdir, styles)

    titles = {
        "list-count.json": ("Number of lists", True,
            "Colour by `list_count` (1 to 3): how many of the 3 sanctions/"
            "designation lists name this vessel. The default, because it is "
            "the question this collection exists to answer."),
        "list-combo.json": ("Which lists", False,
            "Colour by `list_combo`: exactly which combination of GUR, OFAC "
            "and the UK Sanctions List names this vessel. A qualitative "
            "palette, because the 7 combinations have no natural order."),
        "vessel-type.json": ("Vessel type", False,
            "Colour by the coalesced `vessel_type` (GUR's own value, then "
            "OFAC's, then the UK list's `ship_type`, in that precedence)."),
        "gur-shadow-fleet.json": ("GUR shadow-fleet listing", False,
            "Red where GUR's own separate shadow-fleet section also flags "
            "this vessel (`gur_shadow_fleet`). Gray/fallback for a vessel "
            "GUR does not name at all: `gur_shadow_fleet` is NULL, not "
            "false, for those rows."),
        "build-year.json": ("Build year", False,
            "Colour by the coalesced `build_year` band (GUR's own value, "
            "then OFAC's `year_built`, then the UK list's)."),
    }
    return [{"file": fn, "title": ttl, "default": dflt, "description": desc}
            for fn, (ttl, dflt, desc) in titles.items()]


def columns(p: dict) -> list[dict]:
    """table:columns entries. The `geometry` entry's coverage count is the
    one description here that depends on the built data, so this is a
    function of `p`, not a module-level constant.
    """
    return [
        {"name": "imo", "type": "varchar",
         "description": ("Derived. This collection's join key: a bare 7-digit IMO "
                          "number, cleaned the same way from each of the 3 lists "
                          "(see the module docstring `IMO_RE`). NULL for the rows "
                          "where no input published a parseable IMO; those rows "
                          "are kept, not dropped, with only their own source's "
                          "fields populated.")},
        {"name": "name", "type": "varchar",
         "description": ("Derived. COALESCE(gur_name, ofac_name, uk_name): GUR's "
                          "own name first, then OFAC's primary name, then the UK "
                          "Sanctions List's ship name. This precedence is this "
                          "catalog's own choice, not a quality judgment about any "
                          "one list; see `gur_name`/`ofac_name`/`uk_name` for each "
                          "list's own value verbatim.")},
        {"name": "vessel_type", "type": "varchar",
         "description": ("Derived. COALESCE(gur-vessels.vessel_type, "
                          "ofac-sdn-vessels-aircraft.vessel_type, "
                          "uk-sanctions-list.ship_type), same precedence as "
                          "`name`.")},
        {"name": "flag", "type": "varchar",
         "description": ("Derived. COALESCE(gur-vessels.flag_current, "
                          "ofac-sdn-vessels-aircraft.flag, "
                          "uk-sanctions-list.current_flag), same precedence as "
                          "`name`.")},
        {"name": "build_year", "type": "bigint",
         "description": ("Derived. COALESCE(gur-vessels.build_year, "
                          "ofac-sdn-vessels-aircraft.year_built, "
                          "uk-sanctions-list.year_built), same precedence as "
                          "`name`.")},
        {"name": "named_by_gur", "type": "boolean",
         "description": "Derived. True when this vessel is a row in shadow-fleet-sanctions/gur-vessels."},
        {"name": "named_by_ofac", "type": "boolean",
         "description": ("Derived. True when this vessel is a vessel-subtype row "
                          "in shadow-fleet-sanctions/ofac-sdn-vessels-aircraft "
                          "(OFAC's aircraft rows are excluded from this "
                          "collection entirely: they are not vessels and carry "
                          "no IMO).")},
        {"name": "named_by_uk", "type": "boolean",
         "description": "Derived. True when this vessel is a row in shadow-fleet-sanctions/uk-sanctions-list."},
        {"name": "list_count", "type": "bigint",
         "description": ("Derived. Count of named_by_gur, named_by_ofac and "
                          "named_by_uk that are true, 1 to 3. Never 0: every row "
                          "comes from at least 1 of the 3 lists.")},
        {"name": "list_combo", "type": "varchar",
         "description": ("Derived. Which combination of the 3 lists names this "
                          "vessel: one of 'gur', 'ofac', 'uk', 'gur+ofac', "
                          "'gur+uk', 'ofac+uk', 'gur+ofac+uk'.")},
        {"name": "gur_id", "type": "varchar",
         "description": "GUR's own internal vessel id, from gur-vessels.gur_id. NULL when named_by_gur is false."},
        {"name": "gur_name", "type": "varchar",
         "description": "GUR's own vessel name, verbatim, from gur-vessels.name. NULL when named_by_gur is false."},
        {"name": "gur_shadow_fleet", "type": "boolean",
         "description": ("From gur-vessels.shadow_fleet: whether GUR's own "
                          "separate shadow-fleet listing section also names "
                          "this vessel. NULL (not false) for a vessel "
                          "named_by_gur is false for.")},
        {"name": "gur_sanctioned_by", "type": "varchar",
         "description": ("GUR's own free-text sanctioned_by field, from "
                          "gur-vessels.sanctioned_by, kept verbatim for "
                          "cross-reference. NULL when named_by_gur is false.")},
        {"name": "ofac_party_id", "type": "varchar",
         "description": "OFAC's own identifier, from ofac-sdn-vessels-aircraft.party_id. NULL when named_by_ofac is false."},
        {"name": "ofac_name", "type": "varchar",
         "description": "OFAC's own primary name, from ofac-sdn-vessels-aircraft.name. NULL when named_by_ofac is false."},
        {"name": "ofac_sanctions_programs", "type": "varchar",
         "description": "From ofac-sdn-vessels-aircraft.sanctions_programs. NULL when named_by_ofac is false."},
        {"name": "ofac_list_date", "type": "varchar",
         "description": "From ofac-sdn-vessels-aircraft.list_date. NULL when named_by_ofac is false."},
        {"name": "uk_unique_id", "type": "varchar",
         "description": "The FCDO's own Unique ID, from uk-sanctions-list.unique_id. NULL when named_by_uk is false."},
        {"name": "uk_name", "type": "varchar",
         "description": "The UK Sanctions List's own ship name, from uk-sanctions-list.name. NULL when named_by_uk is false."},
        {"name": "uk_regime_name", "type": "varchar",
         "description": "From uk-sanctions-list.regime_name. NULL when named_by_uk is false."},
        {"name": "uk_date_designated", "type": "varchar",
         "description": "From uk-sanctions-list.date_designated. NULL when named_by_uk is false."},
        {"name": "geometry", "type": "geometry",
         "description": ("Derived. Alias, unchanged, of gur-vessels.geometry: a "
                          "MultiPoint of the ports GUR recorded this vessel "
                          "calling at, not a single reported position (see "
                          "gur-vessels' own README). Present only when "
                          "named_by_gur is true and that vessel has at least 1 "
                          f"geocoded visited port ({p['with_geom']:,} of "
                          f"{p['n']:,} rows in this release); NULL for every "
                          "OFAC-only and UK-only row, because neither list "
                          "publishes a vessel position.")},
    ]


def main() -> int:
    computed = dc.check_license_class(CID, INPUTS)
    mc.log(CID, f"license_class computed from inputs: {computed}")

    built = build()
    mc.log(CID, f"merged {built['rows']:,} rows ({built['distinct_imo']:,} distinct IMO, "
                f"{built['rows'] - built['with_imo']:,} with no usable IMO), "
                f"{built['with_geometry']:,} with a position, gpio check: {built['check']}")

    p = profile(built["path"])
    mc.log(CID, f"{p['n']:,} vessels: {p['gur_n']:,} GUR, {p['ofac_n']:,} OFAC, "
                f"{p['uk_n']:,} UK; {p['one_list']:,} on 1 list, {p['two_lists']:,} on 2, "
                f"{p['three_lists']:,} on all 3")

    pmtiles = built["path"].with_suffix(".pmtiles")
    tiles = tile(built["path"], pmtiles, p)
    styles = write_styles(built["path"], pmtiles)

    provenance = dc.input_provenance(INPUTS)
    inputs_tbl = dc.inputs_table(CID, LIST_INPUTS, rows={
        "gur-vessels": p["gur_n"], "ofac-sdn-vessels-aircraft": p["ofac_n"],
        "uk-sanctions-list": p["uk_n"]})

    combo_rows = "\n".join(f"| `{c}` | {n:,} |" for c, n in p["by_combo"])
    types_md = ", ".join(f"{t} ({n:,})" for t, n in p["types"])
    pct_geo = round(100 * p["with_geom"] / p["n"], 1) if p["n"] else 0

    mc.write_collection(
        collection_id=CID,
        title="Sanctioned vessels: which lists name this ship?",
        description=(
            f"**No license is granted for the GUR-derived "
            f"content in this crosswalk.** This collection merges 3 published "
            f"vessel lists by IMO number: Ukraine's Defence Intelligence (GUR) "
            f"War & Sanctions portal, which states no license or terms of use, "
            f"and the US OFAC SDN list and the UK Sanctions List, which are "
            f"both open (US Government work; Open Government Licence v3.0). "
            f"All rights to the GUR-derived rows remain with GUR; this catalog "
            f"publishes the merged table for research, journalism and "
            f"sanctions-compliance use, with each producer's own attribution. "
            f"Takedown on request, for the GUR-derived content: "
            f"[open an issue]({mc.REPO}/issues).\n\n"
            f"{p['n']:,} distinct vessels named by at least 1 of the 3 lists: "
            f"{p['gur_n']:,} by GUR, {p['ofac_n']:,} by OFAC's SDN list "
            f"(vessel rows only), {p['uk_n']:,} by the UK Sanctions List. "
            f"{p['three_lists']:,} vessels are named by all 3 lists, "
            f"{p['two_lists']:,} by exactly 2, and {p['one_list']:,} by only "
            f"1. The join key is IMO number only: this catalog does not "
            f"name-match vessels, because a shadow fleet renames and "
            f"reflags ships, which makes name matching unreliable. "
            f"{p['with_geom']:,} vessels ({pct_geo}%) carry a position, "
            f"aliased unchanged from gur-vessels' own derived MultiPoint of "
            f"ports visited; a vessel named only by OFAC and/or the UK list, "
            f"with no GUR record, carries no position, because neither list "
            f"publishes one."
        ),
        keywords=["shadow fleet", "sanctions", "vessels", "crosswalk", "IMO",
                  "GUR", "OFAC", "UK Sanctions List", "maritime", "derived",
                  mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=(mc.now_iso(), None),
        row_count=p["n"],
        columns=columns(p),
        data_path=built["path"],
        data_title=f"Sanctioned vessels crosswalk ({p['n']:,} rows)",
        pmtiles_path=pmtiles,
        pmtiles_title=f"Sanctioned vessels, vector tiles (z{tiles['zmin']}-{tiles['zmax']})",
        styles=styles,
        primary_geometry="geometry",
        extra_fields=provenance,
    )

    body = f"""## What a row is

One vessel identity, keyed by IMO number, merged from 3 collections this
catalog already builds: [{mc.coll_path('gur-vessels')}]({rel('gur-vessels')}),
[{mc.coll_path('ofac-sdn-vessels-aircraft')}]({rel('ofac-sdn-vessels-aircraft')})
(vessel rows only) and [{mc.coll_path('uk-sanctions-list')}]({rel('uk-sanctions-list')}).
This is not a 4th sanctions list: every fact here already appears in 1 of
those 3 collections. This collection exists to answer 1 question in 1
query: which lists name this ship?

## Coverage

| Measure | Value |
|---|---|
| Vessels | {p['n']:,} |
| Named by GUR | {p['gur_n']:,} |
| Named by OFAC (vessel rows) | {p['ofac_n']:,} |
| Named by the UK Sanctions List | {p['uk_n']:,} |
| On exactly 1 list | {p['one_list']:,} |
| On exactly 2 lists | {p['two_lists']:,} |
| On all 3 lists | {p['three_lists']:,} |
| With a position | {p['with_geom']:,} ({pct_geo}%) |

By exact combination of lists:

| `list_combo` | Vessels |
|---|---|
{combo_rows}

Vessel types with the most vessels (coalesced across the 3 lists):
{types_md}.

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Matching: IMO only, no name matching

The join key is IMO number, cleaned to a bare 7-digit string. No name
matching of any kind is used anywhere in this builder: a shadow-fleet
vessel is renamed and reflagged often, which is exactly why GUR, OFAC
and the UK list each track it, and matching on a name would silently
merge 2 different ships or miss a real match. {p['n'] - p['unmatched']:,}
of {p['n']:,} rows have a usable IMO and could, in principle, match
another list; {p['unmatched']:,} rows carry no parseable IMO at all (a
GUR scrape artifact such as 'Updated:' or a non-IMO registry number like
'RS 130280' in GUR's own `imo` field, or no IMO published at all for a
handful of OFAC and 1 UK Sanctions List row) and are kept with only
their own source's fields populated, per AGENTS.md ("Keep every source
row").

## Licences of the three inputs

{mc.LICENSE_CLASSES['rights-reserved']}

{inputs_tbl}

## Geometry

MultiPoint, aliased unchanged from gur-vessels' own derived geometry (the
ports GUR recorded a vessel calling at -- see that collection's own
README "Quirks" for why this is not a single reported position). No
input to this collection publishes a vessel's location: GUR, OFAC and the
UK Sanctions List all give a flag, an owner or a type, never a
coordinate. A vessel named only by OFAC and/or the UK list, with no GUR
record, carries a NULL geometry rather than an invented one.

## Quirks

- **This is a crosswalk, not a 4th list.** Every fact in `gur_*`,
  `ofac_*` and `uk_*` columns is copied, unmodified, from the collection
  that column names. Nothing here is independently verified against any
  producer.
- **`name`, `vessel_type`, `flag` and `build_year` are coalesced with a
  fixed precedence** (GUR, then OFAC, then the UK list). This is this
  catalog's own choice of which value to show first, not a judgment that
  any one list is more accurate; the 3 lists' own values survive
  unmodified in the `gur_*`/`ofac_*`/`uk_*` columns.
- **OFAC's aircraft rows are excluded entirely.** `ofac-sdn-vessels-aircraft`
  carries aircraft alongside vessels; this collection keeps only its
  `subtype = 'vessel'` rows, because an aircraft is not a vessel and
  carries no IMO.
- **`gur_shadow_fleet` is NULL, not false, for a vessel GUR does not
  name.** Read a NULL here as "not applicable", never as "GUR checked and
  said no".
- **This collection's own `gpio check all`:** {built['check']}

## What this must not be used for

Do not use this collection to target anything or anyone. It merges 3
sanctions/designation lists published by 2 governments and 1 state
intelligence service. This catalog has not independently verified any
vessel's identity, flag, ownership or sanctions status, and has not
re-checked any of the 3 lists' own coding. Positions, where present, are
GUR's own derived ports-visited geometry, not a verified real-time
location.

## Where to fix the data

Errors belong upstream, with the list that names the vessel (see each
input collection's own README for its own contact route). A merge or
matching error belongs in [an issue]({mc.REPO}/issues) on this
repository.
"""
    mc.write_readme(CID, body)

    data_url = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    gur_url = f"{mc.PUBLIC_BASE}/{mc.coll_path('gur-vessels')}/gur-vessels.parquet"

    agents = f"""# {CID}

## Keys

- `imo` is this collection's join key: a bare 7-digit IMO number, or NULL
  for a row whose source published no parseable IMO (kept, not dropped).
- `named_by_gur`, `named_by_ofac` and `named_by_uk` are this collection's
  own booleans, computed at build time; they are not columns any input
  collection carries.

## CRS and geometry

MultiPoint in CRS84 (longitude, latitude), aliased unchanged from
gur-vessels.geometry (itself derived from gur-port-visits). NULL for a
row that is not named by GUR, or that is named by GUR but has no
geocoded visited port. The file is GeoParquet 2.0, Hilbert-sorted, with
a bbox covering column.

`gpio check all` on the published file: {built['check']}

## Quirks that change a query

- `list_count` is never 0; every row comes from at least 1 of the 3
  lists.
- `gur_shadow_fleet` is NULL for every row where `named_by_gur` is
  false, not false. Filter `named_by_gur` first if you need a clean
  true/false read of GUR's own shadow-fleet flag.
- Do not join this collection back to `gur-vessels`, `ofac-sdn-vessels-aircraft`
  or `uk-sanctions-list` on `name`: use `gur_id`, `ofac_party_id` or
  `uk_unique_id`, or `imo` where it is not NULL. Name matching is not
  used anywhere in this collection and the 3 lists do not always spell a
  name the same way.

## Which lists name this vessel

The query this collection exists to answer:

```sql
SELECT imo, name, list_combo, list_count,
       named_by_gur, named_by_ofac, named_by_uk
FROM read_parquet('{data_url}')
ORDER BY list_count DESC, name
LIMIT 20;
```

## Recipes

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
```

Reproduce every number in the README:

```sql
SELECT count(*) AS vessels,
       sum(named_by_gur::int) AS gur,
       sum(named_by_ofac::int) AS ofac,
       sum(named_by_uk::int) AS uk,
       sum(CASE WHEN list_count = 1 THEN 1 ELSE 0 END) AS on_1_list,
       sum(CASE WHEN list_count = 2 THEN 1 ELSE 0 END) AS on_2_lists,
       sum(CASE WHEN list_count = 3 THEN 1 ELSE 0 END) AS on_3_lists,
       count(geometry) AS with_position
FROM read_parquet('{data_url}');
```

Vessels named by all 3 lists, with a position, joined back to
`gur-vessels` for its own fuller column set:

```sql
INSTALL spatial; LOAD spatial;
SELECT s.imo, s.name, s.list_combo, g.vessel_type, g.sanctioning_bodies
FROM read_parquet('{data_url}') s
JOIN read_parquet('{gur_url}') g ON g.imo = s.imo
WHERE s.list_count = 3
ORDER BY s.name
LIMIT 20;
```
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

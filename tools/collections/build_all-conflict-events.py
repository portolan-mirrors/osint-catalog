#!/usr/bin/env python3
"""all-conflict-events: the featured entry point, at the catalog root.

Merges 4 already-built collections onto the shared conflict-events core
(AGENTS.md "The shared event core": `event_id`, `event_date`, `iso3`,
`geo_precision`, `fatalities`, `source_url`, `geometry`) plus `source`
(which input the row came from) and a normalized `event_class` this
catalog defines across all 4. No row's own content is reinterpreted
beyond that mapping; every number in this file's docs comes from a query
against the built output, never a hand count.

Inputs (exactly these 4; AGENTS.md "Three collection modes" and this
registry entry's `inputs`; do not widen the set here, that is a
maintainer decision -- see the README's "Not included" note):

    conflict-events/ucdp-ged                  CC BY 4.0
    conflict-events/ucdp-candidate             CC BY 4.0
    gdelt/gdelt-conflict-events                 GDELT's own terms
    conflict-events/crowd-counting-consortium   CC0 1.0

All 4 are `open` (AGENTS.md: "public domain, CC0, CC BY, OGL, GDELT's own
terms"); none is ODbL or CC BY-SA, so this collection's own license_class
is `open`, not `share-alike` -- tools/derived_common.py computes this from
the registry and raises if that is ever not true.

License: open (derived; see tools/sources.d/_featured.json license_note
and this collection's README "Licences of the four inputs").
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import osintcommon as mc  # noqa: E402
import osint_styles as st  # noqa: E402
import ucdp_styles as us  # noqa: E402
import derived_common as dc  # noqa: E402

CID = "all-conflict-events"
INPUTS = mc.entry(CID)["inputs"]  # ["ucdp-ged", "ucdp-candidate", "gdelt-conflict-events",
                                  #  "crowd-counting-consortium"], per the registry entry.

# --- The event_class vocabulary ---------------------------------------------
# A small, cross-source vocabulary. Every value traces to a cited code list;
# nothing here is invented past that mapping. `event_class_detail` keeps each
# input's own label verbatim alongside the normalized class, so a reader who
# wants UCDP's own 3-way split (state-based vs non-state vs one-sided), or
# GDELT's 5 CAMEO roots, loses nothing by reading the merged table.
EVENT_CLASS_MEANING = {
    "armed_conflict": "Organized armed violence between identifiable forces "
                       "(a state's armed forces, a rebel group, another "
                       "organized non-state armed group).",
    "one_sided_violence": "Violence by an organized actor against people "
                           "who are not fighting back with organized "
                           "force of their own.",
    "coercion_repression": "Coercion short of the violence above: "
                            "blockade, property seizure or destruction, "
                            "arrest or detention, expulsion, or another "
                            "restriction one side imposes on another.",
    "protest_demonstration": "Collective public demonstration, protest, "
                              "rally, march or civil disobedience.",
}
# UCDP GED Codebook v26.1 (ucdp-ged and ucdp-candidate share this codebook
# and this exact `type_of_violence` field; both collections cite the same
# PDF). https://ucdp.uu.se/downloads/ged/ged261.pdf, `type_of_violence`:
# 1 state-based conflict, 2 non-state conflict, 3 one-sided violence. UCDP's
# 3-way split survives untouched in `event_class_detail`; this catalog folds
# 1 and 2 into one `armed_conflict` class because both are organized armed
# force exchanged between 2 sides, which is the distinction this catalog's
# vocabulary draws (vs. one-sided violence, where only 1 side uses force).
UCDP_TOV_TO_CLASS = {1: "armed_conflict", 2: "armed_conflict", 3: "one_sided_violence"}
# GDELT Event Codebook V2.0 (gdelt-conflict-events source_assets
# "event_codebook") and the CAMEO event-code lookup (source_assets
# "cameo_eventcodes"); gdelt-conflict-events is already filtered to exactly
# these 5 CAMEO root codes. 14 PROTEST, 17 COERCE, 18 ASSAULT, 19 FIGHT,
# 20 USE UNCONVENTIONAL MASS VIOLENCE. FIGHT (conventional military force
# between actors) maps to armed_conflict; ASSAULT and USE UNCONVENTIONAL
# MASS VIOLENCE (targeted physical violence, up to mass killing) both map
# to one_sided_violence; COERCE (non-violent compulsion: blockade, seizure,
# arrest, threat) maps to coercion_repression; PROTEST maps to
# protest_demonstration. GDELT's own root code and description survive
# verbatim in `event_class_detail`.
GDELT_ROOT_TO_CLASS = {
    "14": "protest_demonstration",
    "17": "coercion_repression",
    "18": "one_sided_violence",
    "19": "armed_conflict",
    "20": "one_sided_violence",
}
# Crowd Counting Consortium's own Phase 3 coding guidelines (distributed
# alongside the public CSV on the same Harvard Dataverse record cited in
# tools/sources.d/conflict-events.json) describe `event_type` as free text
# naming the action: every value this release holds (osint_styles.classes()
# against the built file) is some combination of demonstration, protest,
# rally, march, civil disobedience or counter-protest. None describes
# organized armed violence, so every CCC row maps to protest_demonstration;
# CCC's own `event_type` text survives verbatim in `event_class_detail`.

TILE_PROPS = ["event_id", "event_date", "year", "iso3", "geo_precision",
              "fatalities", "source", "event_class", "event_class_detail"]


def rel(cid: str) -> str:
    return mc.browser_url(f"{mc.coll_path(cid)}/collection.json")


def _sql_str(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


def _case(column: str, mapping: dict) -> str:
    whens = " ".join(
        f"WHEN {k if isinstance(k, int) else _sql_str(k)} THEN {_sql_str(v)}"
        for k, v in mapping.items())
    return f"CASE {column} {whens} END"


def _input_path(cid: str) -> str:
    # The staged file, or the published URL on a runner that stages
    # nothing but the collection it just built. See mc.sibling_parquet.
    return mc.sibling_parquet(cid)


def build() -> dict:
    """Merge the 4 inputs, verify event_id uniqueness, Hilbert-sort and
    write GeoParquet 2.0 through osintcommon.gpio_sort.
    """
    import duckdb
    import geopandas as gpd

    con = duckdb.connect()
    # An input may be a published URL. See mc.sibling_parquet.
    con.execute("INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;")

    ged_path = _input_path("ucdp-ged")
    cand_path = _input_path("ucdp-candidate")
    gdelt_path = _input_path("gdelt-conflict-events")
    ccc_path = _input_path("crowd-counting-consortium")

    def ucdp_branch(path: str, source: str) -> str:
        return f"""
        SELECT event_id, event_date, iso3, geo_precision, fatalities, source_url,
               {_sql_str(source)} AS source,
               {_case("type_of_violence", UCDP_TOV_TO_CLASS)} AS event_class,
               type_of_violence_desc AS event_class_detail,
               geometry
        FROM read_parquet({_sql_str(path)})
        """

    gdelt_branch = f"""
        SELECT {_sql_str('gdelt-conflict-events-')} || CAST(event_id AS VARCHAR) AS event_id,
               event_date, iso3, geo_precision, fatalities, source_url,
               {_sql_str(mc.coll_path("gdelt-conflict-events"))} AS source,
               {_case("event_root_code", GDELT_ROOT_TO_CLASS)} AS event_class,
               event_root_desc AS event_class_detail,
               geometry
        FROM read_parquet({_sql_str(gdelt_path)})
        """

    ccc_branch = f"""
        SELECT event_id, event_date, iso3, geo_precision, fatalities, source_url,
               {_sql_str(mc.coll_path("crowd-counting-consortium"))} AS source,
               'protest_demonstration' AS event_class,
               event_type AS event_class_detail,
               geometry
        FROM read_parquet({_sql_str(ccc_path)})
        """

    merge_sql = " UNION ALL ".join([
        ucdp_branch(ged_path, mc.coll_path("ucdp-ged")),
        ucdp_branch(cand_path, mc.coll_path("ucdp-candidate")),
        gdelt_branch,
        ccc_branch,
    ])

    con.execute(f"CREATE OR REPLACE TABLE merged AS "
                f"SELECT *, extract(year FROM event_date) AS year "
                f"FROM ({merge_sql})")

    # event_id must be unique across the whole merge (AGENTS.md "Build
    # rules"). Each input already namespaces its own event_id with its own
    # collection id as a prefix (verified below per source), and the 4
    # prefixes are mutually exclusive strings, so a collision would mean a
    # bug in this builder or in an input, not a 1-in-a-billion coincidence.
    total, distinct_ids = con.execute(
        "SELECT count(*), count(DISTINCT event_id) FROM merged").fetchone()
    if total != distinct_ids:
        raise SystemExit(
            f"{CID}: event_id is not unique: {total} rows, {distinct_ids} "
            "distinct event_id values")

    per_source = con.execute(
        "SELECT source, count(*) FROM merged GROUP BY 1 ORDER BY 1").fetchall()
    for source, n in per_source:
        dup = con.execute(
            "SELECT count(*) - count(DISTINCT event_id) FROM merged WHERE source = ?",
            [source]).fetchone()[0]
        if dup:
            raise SystemExit(f"{CID}: {dup} duplicate event_id within {source} alone")

    with_geom = con.execute("SELECT count(*) FROM merged WHERE geometry IS NOT NULL").fetchone()[0]

    df = con.execute("SELECT * FROM merged").df()
    con.close()

    # DuckDB's .df() turns a DATE column into pandas datetime64 (midnight
    # timestamps); cast to Python date objects so pyarrow stores event_date
    # as a real date32 column, the same move every other builder in this
    # catalog makes (see ucdp_common.convert, build_crowd-counting-consortium.py).
    df["event_date"] = df["event_date"].dt.date

    # duckdb's Python client returns a GEOMETRY column as bytearray, not
    # bytes; shapely.from_wkb (via geopandas.GeoSeries.from_wkb) only
    # accepts bytes or str.
    wkb = df.pop("geometry").map(lambda b: bytes(b) if b is not None else None)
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
        "per_source": per_source, "check": check,
    }


def profile(path: Path) -> dict:
    """Numbers the docs quote. Every one comes from this query."""
    import duckdb

    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    n, with_geom, countries, min_date, max_date, total_fat = con.execute(
        "SELECT count(*), count(geometry), count(DISTINCT iso3), "
        "min(event_date), max(event_date), sum(fatalities) FROM read_parquet(?)",
        [path.as_posix()]).fetchone()
    by_source = con.execute(
        "SELECT source, count(*), count(geometry) FROM read_parquet(?) "
        "GROUP BY 1 ORDER BY 2 DESC", [path.as_posix()]).fetchall()
    by_class = con.execute(
        "SELECT event_class, count(*), sum(fatalities) FROM read_parquet(?) "
        "GROUP BY 1 ORDER BY 2 DESC", [path.as_posix()]).fetchall()
    by_geo = con.execute(
        "SELECT geo_precision, count(*) FROM read_parquet(?) GROUP BY 1 ORDER BY 2 DESC",
        [path.as_posix()]).fetchall()
    bbox = con.execute(
        "SELECT min(ST_XMin(geometry)), min(ST_YMin(geometry)), "
        "max(ST_XMax(geometry)), max(ST_YMax(geometry)) FROM read_parquet(?) "
        "WHERE geometry IS NOT NULL", [path.as_posix()]).fetchone()
    con.close()
    return {
        "n": n, "with_geom": with_geom, "countries": countries,
        "min_date": min_date.isoformat(), "max_date": max_date.isoformat(),
        "total_fatalities": total_fat, "by_source": by_source,
        "by_class": by_class, "by_geo": by_geo, "bbox": list(bbox),
    }


def tile(parquet: Path, pmtiles: Path, p: dict) -> dict:
    t = mc.tylertoo(
        parquet, pmtiles, layer=CID,
        name="All conflict events (merged)",
        description=(f"{p['n']:,} conflict events merged from 4 collections, "
                      f"{p['min_date']} to {p['max_date']}"),
        attribution="UCDP; The GDELT Project; Crowd Counting Consortium",
        include=TILE_PROPS)
    mc.log(CID, f"pmtiles {pmtiles.stat().st_size:,} bytes "
                f"z{t['zmin']}-{t['zmax']}, largest tile {t['max_tile_bytes']:,} bytes")
    return t


def write_styles(parquet: Path, pmtiles: Path) -> list[dict]:
    """6 styles: source (default, re-exposing each input's own hue),
    event class, fatalities, geo precision, year band, curated vs
    machine-coded. Every class list and every band comes from the built
    file with osint_styles.classes()/nonempty_bands(), never hand-written.
    """
    cdir = mc.catalog_dir(CID)
    attribution = "UCDP; The GDELT Project; Crowd Counting Consortium"

    def doc(name, layers):
        return mc.style_doc(CID, pmtiles.name, name, layers, attribution)

    # Source. The one style this catalog's derived collections deliberately
    # do NOT paint in the slate "synthesis ink" (tools/derived_common.py):
    # it re-exposes each INPUT collection's own hue, so a reader can see
    # which producer reported each event. 3 of the 4 inputs share the
    # conflict-events group hue, so this reads 3 positions along that
    # group's own ramp (dark, anchor, light) plus gdelt's own purple anchor,
    # rather than collapsing the 3 orange siblings to 1 colour.
    conflict_ramp = st.ramp("ucdp-ged", 3)  # [light, anchor, dark]
    gdelt_colour = st.ramp("gdelt-conflict-events", 1)[0]
    source_colours = {
        mc.coll_path("ucdp-ged"): conflict_ramp[2],
        mc.coll_path("ucdp-candidate"): conflict_ramp[1],
        mc.coll_path("crowd-counting-consortium"): conflict_ramp[0],
        mc.coll_path("gdelt-conflict-events"): gdelt_colour,
    }
    sources_present = [v for v, _ in st.classes(parquet, "source")]
    source_pairs = [(v, source_colours[v]) for v in sources_present]

    # Event class. 4 classes, this catalog's own normalized vocabulary.
    classes = st.classes(parquet, "event_class")
    class_pairs = list(zip([v for v, _ in classes], st.ramp(CID, len(classes))))

    # Fatalities. Red is reserved for fatalities and destruction
    # (AGENTS.md palette). gdelt-conflict-events rows are always NULL here
    # (GDELT carries no casualty count), so they fall to the fallback
    # colour, same as a NULL geo_precision row does elsewhere in this
    # catalog.
    max_fat = __import__("duckdb").connect().execute(
        f"SELECT max(fatalities) FROM read_parquet('{parquet.as_posix()}')").fetchone()[0]
    fat_edges = st.nonempty_bands(parquet, "fatalities", [1, 10, 100, 1000])
    fat_colours = us.red_steps(len(fat_edges) + 1)
    fat_radius = st.sqrt_radius("fatalities", [
        (0, 1.4), (10, 3), (100, 6), (1000, 10), (max(max_fat, 1000), 20)])

    # Geo precision. Reused from ucdp_styles, which is generic in the
    # collection id it ramps against, not UCDP-specific: country is always
    # osint_styles.IMPRECISE, the other 4 tiers get a ramp.
    geo = st.classes(parquet, "geo_precision")
    geo_pairs = us.geo_precision_pairs(CID, [v for v, _ in geo])

    # Year band. Decade-scale bands over the merged 1989-2026 span.
    year_edges = st.nonempty_bands(parquet, "year", [2000, 2010, 2020])
    year_colours = st.ramp(CID, len(year_edges) + 1)

    # Curated vs machine-coded. UCDP GED/Candidate and CCC are each coded
    # by a research team against a documented protocol; gdelt-conflict-events
    # is coded automatically by GDELT's NLP pipeline (CAMEO). Same `source`
    # column as the source style, grouped to 2 classes instead of 4, so it
    # answers a different question: not "which producer" but "coded by a
    # person or by software".
    curated_sources = [v for v in sources_present if v != mc.coll_path("gdelt-conflict-events")]
    coding_colours = st.ramp(CID, 2)  # [light, dark]
    coding_pairs = [(v, coding_colours[1]) for v in curated_sources]
    if mc.coll_path("gdelt-conflict-events") in sources_present:
        coding_pairs.append((mc.coll_path("gdelt-conflict-events"), coding_colours[0]))

    styles = {
        "source.json": doc(
            "Events by source collection",
            st.circles(CID, mc.match("source", source_pairs), layer_id="source")),
        "event-class.json": doc(
            "Events by class",
            st.circles(CID, mc.match("event_class", class_pairs), layer_id="event-class")),
        "fatalities.json": doc(
            "Events by fatalities",
            st.circles(CID, mc.step("fatalities", fat_colours[0],
                                     list(zip(fat_edges, fat_colours[1:]))),
                        layer_id="fatalities", radius=fat_radius)),
        "geo-precision.json": doc(
            "Events by location precision",
            st.circles(CID, mc.match("geo_precision", geo_pairs, fallback=st.IMPRECISE),
                        layer_id="geo-precision")),
        "year-band.json": doc(
            "Events by year",
            st.circles(CID, mc.step("year", year_colours[0],
                                     list(zip(year_edges, year_colours[1:]))),
                        layer_id="year-band")),
        "coding-method.json": doc(
            "Curated vs machine-coded",
            st.circles(CID, mc.match("source", coding_pairs), layer_id="coding-method")),
    }
    mc.write_style_files(cdir, styles)

    titles = {
        "source.json": ("Source collection", True,
                         "Colour by `source`: which of the 4 input collections reported "
                         "the event. The default, because this collection exists to show "
                         "that these 4 producers can sit on 1 map."),
        "event-class.json": ("Event class", False,
                              "Colour by `event_class`, this catalog's normalized "
                              "vocabulary across all 4 inputs. See the README for the "
                              "mapping from each input's own coding."),
        "fatalities.json": ("Fatalities", False,
                             "Colour and radius by `fatalities`, square-root scaled. "
                             "Always NULL (fallback colour, no radius scaling beyond the "
                             "minimum) for `gdelt/gdelt-conflict-events` rows, which carry "
                             "no casualty count."),
        "geo-precision.json": ("Location precision", False,
                                "Colour by `geo_precision`. Gray marks `country` (a "
                                "producer's own country centroid) and also a NULL row: "
                                "neither is a located point."),
        "year-band.json": ("Year", False, "Colour by `year`, in decade-scale bands."),
        "coding-method.json": ("Curated vs machine-coded", False,
                                "Colour by `source`, grouped to 2 classes: UCDP GED/"
                                "Candidate and Crowd Counting Consortium are each coded by "
                                "a research team against a documented protocol; GDELT is "
                                "coded automatically by its own NLP pipeline."),
    }
    return [{"file": fn, "title": ttl, "default": dflt, "description": desc}
            for fn, (ttl, dflt, desc) in titles.items()]


# Columns the merged file carries. Every one is Derived: this collection's
# own content is entirely computed from the 4 inputs (AGENTS.md "Generated
# files" convention: mark a computed column "Derived.").
COLUMNS: list[dict] = [
    {"name": "event_id", "type": "varchar",
     "description": ("Derived. This collection's cross-source event key. "
                      "Carried through unchanged from ucdp-ged, ucdp-candidate "
                      "and crowd-counting-consortium, each of which already "
                      "namespaces its own key with its own collection id "
                      "('<collection-id>-' || <that collection's own id>); "
                      "for gdelt-conflict-events (whose own event_id is "
                      "GDELT's bare GlobalEventID, not namespaced) this "
                      "collection prepends 'gdelt-conflict-events-'. Globally "
                      "unique across the whole merge; verified by the "
                      "builder at build time (count(*) = count(DISTINCT "
                      "event_id)).")},
    {"name": "event_date", "type": "date",
     "description": ("Derived. Alias of the input's own event_date. See "
                      "that input's own AGENTS.md for exactly what it "
                      "aliases: UCDP's date_start, GDELT's Day, or CCC's "
                      "date.")},
    {"name": "year", "type": "bigint",
     "description": "Derived. extract(year FROM event_date). Not present in any input; added here for the year-band style and quick filtering."},
    {"name": "iso3", "type": "varchar",
     "description": "Derived. Alias of the input's own iso3. NULL where the input's own iso3 is NULL (gdelt-conflict-events: no FIPS-to-ISO3 match for the row's ActionGeo_CountryCode)."},
    {"name": "geo_precision", "type": "varchar",
     "description": ("Derived. Alias of the input's own geo_precision "
                      "(AGENTS.md 'The shared event core': exact, locality, "
                      "adm2, adm1 or country), or NULL. See that input's own "
                      "README for its exact mapping from the producer's own "
                      "precision code.")},
    {"name": "fatalities", "type": "bigint",
     "description": "Derived. Alias of the input's own fatalities. Always NULL for gdelt-conflict-events rows: GDELT carries no casualty count."},
    {"name": "source_url", "type": "varchar",
     "description": "Derived. Alias of the input's own source_url. Always NULL for ucdp-ged and ucdp-candidate rows: UCDP cites a source by name and date, not a URL."},
    {"name": "source", "type": "varchar",
     "description": ("Derived. Which input collection this row came from, "
                      "as this catalog's own '<group>/<id>' path: one of "
                      "'conflict-events/ucdp-ged', "
                      "'conflict-events/ucdp-candidate', "
                      "'gdelt/gdelt-conflict-events', "
                      "'conflict-events/crowd-counting-consortium'.")},
    {"name": "event_class", "type": "varchar",
     "description": ("Derived. This catalog's normalized vocabulary across "
                      "all 4 inputs: armed_conflict, one_sided_violence, "
                      "coercion_repression, protest_demonstration. Mapped "
                      "from each input's own coding (UCDP's type_of_violence, "
                      "GDELT's CAMEO event_root_code, CCC's event_type); see "
                      "the README's mapping table for the exact rule and "
                      "the cited code list per input.")},
    {"name": "event_class_detail", "type": "varchar",
     "description": ("Derived. Each input's own label for the row, kept "
                      "verbatim: UCDP's type_of_violence_desc, GDELT's "
                      "event_root_desc, or CCC's event_type.")},
    {"name": "geometry", "type": "geometry",
     "description": ("Derived. Alias of the input's own geometry, already "
                      "a CRS84 point in every input; this collection's own "
                      "gpio_sort pass re-sorts and re-bboxes the merged "
                      "table. NULL where an input has no position (none in "
                      "this release; see Quirks).")},
]


def main() -> int:
    computed = dc.check_license_class(CID, INPUTS)
    mc.log(CID, f"license_class computed from inputs: {computed}")

    built = build()
    mc.log(CID, f"merged {built['rows']:,} rows, {built['with_geometry']:,} with a position, "
                f"gpio check: {built['check']}")
    for source, n in built["per_source"]:
        mc.log(CID, f"  {source}: {n:,} rows")

    p = profile(built["path"])
    mc.log(CID, f"{p['n']} events, {p['with_geom']} located, {p['countries']} countries, "
                f"{p['min_date']} to {p['max_date']}, {p['total_fatalities']:,} total fatalities")

    pmtiles = built["path"].with_suffix(".pmtiles")
    tiles = tile(built["path"], pmtiles, p)
    styles = write_styles(built["path"], pmtiles)

    provenance = dc.input_provenance(INPUTS)

    class_rows = "\n".join(
        f"| `{cls}` | {EVENT_CLASS_MEANING[cls]} | {n:,} | "
        f"{(f'{fat:,}' if fat is not None else 'n/a (no input in this class reports fatalities)')} |"
        for cls, n, fat in p["by_class"])
    source_rows_md = "\n".join(
        f"| [`{s}`](../{s}/README.md) | {n:,} | {g:,} |" for s, n, g in p["by_source"])
    geo_rows = "\n".join(f"| `{g or 'NULL'}` | {n:,} |" for g, n in p["by_geo"])
    # dc.inputs_table()'s `rows` dict is keyed by the short input id (what
    # INPUTS holds), not by the "<group>/<id>" path `source` carries.
    rows_by_input = {s.split("/")[-1]: n for s, n, _g in p["by_source"]}
    inputs_tbl = dc.inputs_table(CID, INPUTS, rows=rows_by_input)

    mc.write_collection(
        collection_id=CID,
        title="All Conflict Events",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"This catalog's featured entry point: {p['n']:,} conflict events "
            f"merged from 4 collections already in this catalog -- UCDP GED, "
            f"UCDP Candidate, GDELT conflict events and the Crowd Counting "
            f"Consortium -- onto 1 shared schema, {p['min_date']} to "
            f"{p['max_date']}, across {p['countries']} countries, with "
            f"{p['total_fatalities']:,} total fatalities recorded (GDELT rows "
            f"carry no fatality count). Every row keeps a `source` column "
            f"naming which input reported it, and an `event_class` this "
            f"catalog normalizes across all 4 (armed_conflict, "
            f"one_sided_violence, coercion_repression, protest_demonstration). "
            f"Positions are as each producer reported them and this catalog "
            f"has not verified any of them."
        ),
        keywords=["conflict", "political violence", "fatalities", "merged",
                   "UCDP", "GDELT", "Crowd Counting Consortium", "featured",
                   mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=(f"{p['min_date']}T00:00:00Z", f"{p['max_date']}T00:00:00Z"),
        row_count=p["n"],
        columns=COLUMNS,
        data_path=built["path"],
        data_title=f"All conflict events, merged ({p['n']:,} rows)",
        pmtiles_path=pmtiles,
        pmtiles_title=f"All conflict events, vector tiles (z{tiles['zmin']}-{tiles['zmax']})",
        styles=styles,
        primary_geometry="geometry",
        extra_fields=provenance,
    )

    body = f"""## What a row is

One conflict, protest or political-violence event, merged from 4
collections this catalog already builds, onto 1 shared schema (AGENTS.md
"The shared event core"). This is this catalog's featured entry point:
the layer that shows a reported event can sit on 1 map next to everything
else this catalog holds, joined by location and date.

**Not included.** AGENTS.md names exactly these 4 inputs for this
collection; widening that set is a maintainer decision, not a builder's.
`conflict-events/ucdp-violent-political-protest` is already open and
built in this catalog and is an obvious future candidate: it shares
UCDP's exact schema and would need only 1 more UNION branch. POLECAT was
considered and dropped (see tools/sources.d/_featured.json
`inputs_note`): its licence record contradicts itself between CC0 and a
research-and-education-only restriction, so this catalog classes it
`noncommercial` until that is resolved.

## Coverage

| Measure | Value |
|---|---|
| Events | {p['n']:,} |
| With a position | {p['with_geom']:,} |
| Countries (`iso3`) | {p['countries']} |
| Date range | {p['min_date']} to {p['max_date']} |
| Total fatalities (summed, NULL-safe) | {p['total_fatalities']:,} |

By input collection:

| Input | Rows | With a position |
|---|---|---|
{source_rows_md}

By `geo_precision`:

| geo_precision | Rows |
|---|---|
{geo_rows}

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Licences of the four inputs

{mc.LICENSE_CLASSES['open']} AGENTS.md: a derived collection carries the
most restrictive class of its inputs; all 4 inputs below are `open`
(public domain, CC0, CC BY, or GDELT's own terms), so this collection's
own class is `open`, not `share-alike`.

{inputs_tbl}

## event_class: this catalog's normalized vocabulary

A small vocabulary across all 4 inputs, so a reader can compare them
without learning 3 different coding schemes. Each input's own label
survives verbatim in `event_class_detail`; nothing here replaces it.

| `event_class` | Meaning | Rows | Fatalities (summed) |
|---|---|---|---|
{class_rows}

The mapping, by input:

- **UCDP** (`ucdp-ged`, `ucdp-candidate`): from UCDP's own `type_of_violence`
  ([GED Codebook v26.1](https://ucdp.uu.se/downloads/ged/ged261.pdf)).
  Code 1 (state-based conflict) and code 2 (non-state conflict) both map to
  `armed_conflict` (both sides use organized armed force); code 3
  (one-sided violence) maps to `one_sided_violence`.
- **GDELT** (`gdelt/gdelt-conflict-events`): from GDELT's own CAMEO
  `event_root_code`
  ([GDELT Event Codebook V2.0]({mc.entry('gdelt-conflict-events')['source_assets'][0]['href']}),
  [CAMEO event code lookup]({mc.entry('gdelt-conflict-events')['source_assets'][1]['href']})).
  14 PROTEST maps to `protest_demonstration`; 17 COERCE maps to
  `coercion_repression`; 18 ASSAULT and 20 USE UNCONVENTIONAL MASS VIOLENCE
  both map to `one_sided_violence`; 19 FIGHT maps to `armed_conflict`.
- **Crowd Counting Consortium** (`conflict-events/crowd-counting-consortium`):
  every row maps to `protest_demonstration`. CCC's own `event_type` free
  text (Phase 3 coding guidelines, same Harvard Dataverse record as the
  CSV) names only demonstrations, protests, rallies, marches, civil
  disobedience and counter-protests in this release; none describes
  organized armed violence.

## Quirks

- **`event_id` is re-namespaced for 1 input only.** ucdp-ged, ucdp-candidate
  and crowd-counting-consortium already carry a globally-stable, namespaced
  `event_id`; this collection prepends `'gdelt-conflict-events-'` to
  gdelt-conflict-events's own bare `GlobalEventID` for the same reason.
  Verified unique across all {p['n']:,} rows at build time.
- **`fatalities` is NULL for every GDELT row.** GDELT carries no casualty
  count; do not read a NULL here as 0.
- **`source_url` is NULL for every UCDP row.** UCDP cites a source by name
  and date, not a URL (see ucdp-ged's own AGENTS.md).
- **No NULL geometry in this release.** All 4 inputs already carry a
  position for every row they publish; a future rebuild could still carry
  an unlocated row from an input, and this collection would keep it with a
  NULL geometry rather than drop it, per AGENTS.md.
- **This collection's own `gpio check all`:** {built['check']}

## What this must not be used for

Do not use this collection to target anything or anyone. Positions are as
each producer reported them (UCDP, GDELT or CCC); this catalog has not
verified any position, death count or attribution, and has not re-checked
any producer's own coding. `geo_precision` varies by source: a `country`
or `adm1` row is a centroid, not a located incident, and GDELT alone puts
roughly a third of its rows on such a centroid (see
`gdelt/gdelt-conflict-events`'s own README).

## Licence

{mc.license_notice(CID)}

See the root README's Licenses section for what each class means.

## Where to fix the data

An error in a producer's own coding or coordinates belongs with that
producer (see each input collection's own README). A merge or mapping
error belongs in [an issue]({mc.REPO}/issues) on this repository.

## Further reading

- [Licences of the four inputs](#licences-of-the-four-inputs), above, for each producer's own terms
- [UCDP GED Codebook, Version 26.1](https://ucdp.uu.se/downloads/ged/ged261.pdf)
- [GDELT Event Codebook V2.0]({mc.entry('gdelt-conflict-events')['source_assets'][0]['href']})
- {mc.entry(CID)['citation']}
"""
    mc.write_readme(CID, body)

    data_url = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    gur_url = f"{mc.PUBLIC_BASE}/{mc.coll_path('gur-port-visits')}/gur-port-visits.parquet"
    class_recipe_rows = "\n".join(f"- `{cls}`: {n:,} rows" for cls, n, _f in p["by_class"])

    agents = f"""# {CID}

## Keys

- `event_id` is this collection's own key, globally unique across the
  merge (verified at build time: count(*) = count(DISTINCT event_id)).
  Join other collections in this catalog on `iso3` and `event_date`/space,
  not on `event_id`: it is not a key any input collection shares.
- `source` names the input collection a row came from, as a `<group>/<id>`
  path (e.g. `conflict-events/ucdp-ged`). Join back to that collection's
  own README/AGENTS.md for its full column set; this collection carries
  only the shared core plus `source` and `event_class`/`event_class_detail`.

## CRS and geometry

Point in CRS84 (longitude, latitude), aliased from each input's own
geometry (every input already publishes CRS84 points). The file is
GeoParquet 2.0, Hilbert-sorted, with a bbox covering column.

`gpio check all` on the published file: {built['check']}

## Quirks that change a query

- `fatalities` is NULL for every `gdelt/gdelt-conflict-events` row; `sum(fatalities)`
  is already NULL-safe (DuckDB's `sum` ignores NULL), but `avg(fatalities)`
  is not comparable across sources unless filtered to 1 `source` first.
- `source_url` is NULL for every UCDP row (`conflict-events/ucdp-ged`,
  `conflict-events/ucdp-candidate`).
- `geo_precision` can be NULL (carried through from UCDP's own NULL case,
  `where_prec` 5 or 7). Filter `geo_precision IS NOT NULL` before any
  query that assumes one of the 5 catalog tiers.

## Recipes

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
```

Reproduce every number in the README:

```sql
SELECT count(*) AS events,
       count(geometry) AS with_position,
       count(DISTINCT iso3) AS countries,
       min(event_date) AS first_event,
       max(event_date) AS last_event,
       sum(fatalities) AS total_fatalities
FROM read_parquet('{data_url}');
```

Rows and fatalities by `event_class`:

```sql
SELECT event_class, count(*) AS n, sum(fatalities) AS fatalities
FROM read_parquet('{data_url}')
GROUP BY 1
ORDER BY 2 DESC;
```

{class_recipe_rows}

Rows by `source`, the 4 inputs this collection merges:

```sql
SELECT source, count(*) AS n, count(geometry) AS with_position
FROM read_parquet('{data_url}')
GROUP BY 1
ORDER BY 2 DESC;
```

## The catalog's founding question

Which conflict event sat near a shadow-fleet port visit (docs/HANDOFF.md
"Purpose, in one query"). `ST_DWithin` on plain CRS84 points (not the
`_Spheroid` variant, which is unusable in duckdb-spatial per AGENTS.md
"duckdb-spatial limits") is cheap enough here because the `LIMIT` lets
DuckDB stop pulling rows from either side once it has enough; this is not
true of an unindexed spatial join with no `LIMIT` and no filter over
either table's full size, which AGENTS.md's degree-box-prefilter guidance
in the other collections' AGENTS.md files is for.

```sql
INSTALL spatial; LOAD spatial;
SELECT e.source, e.event_date, e.event_class, e.fatalities,
       v.port_name, v.vessel_name
FROM read_parquet('{data_url}') e
JOIN read_parquet('{gur_url}') v
  ON ST_DWithin(e.geometry, v.geometry, 0.1)
WHERE e.geometry IS NOT NULL
ORDER BY e.event_date DESC
LIMIT 10;
```

Label lon/lat geometry `'OGC:CRS84'` in `ST_Transform`, never `'EPSG:4326'`,
which swaps the axes.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

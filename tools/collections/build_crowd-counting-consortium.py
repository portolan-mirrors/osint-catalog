#!/usr/bin/env python3
"""conflict-events/crowd-counting-consortium: the Crowd Counting Consortium
(CCC) U.S. protest event data, 2025-.

CCC (Harvard Kennedy School's Nonviolent Action Lab) records US protest
events (demonstrations, marches, rallies, strikes and similar actions)
from news reports, social media and public submissions. This mirror is
the current (Phase 3, 2025-) period dataset from CCC's Harvard Dataverse
collection; the 2017-2020 and 2021-2024 period datasets are separate
Dataverse records this builder does not read.

Precision (read before changing TILE_PROPS or adding a style): CCC's own
Phase 2 Data Dictionary documents `lat`/`lon` as "Latitude [or Longitude]
of locality in which the event took place, as resolved by Google Maps
Geocoding API. Note that this is NOT based on address or landmark-level
information where that is given, only on the name of the city or town."
So even though the `location` column often carries a specific address,
intersection or landmark (per the Phase 3 Coding Guidelines), the actual
coordinate is a city/town centroid. This builder therefore sets
`geo_precision` to the catalog's `locality` tier for every row (never
`exact`), and AGENTS.md "Personal data and safety" bars geocoding any more
precisely than that: do not join `location` text back into a more precise
point.

License: CC0 1.0. See docs/HANDOFF.md and tools/sources.d/conflict-events.json.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import osintcommon as mc  # noqa: E402
import osint_styles as st  # noqa: E402

CID = "crowd-counting-consortium"

DATA_DICT = ("Crowd Counting Consortium Phase 2 (2021-2024) Data Dictionary, "
             "https://dataverse.harvard.edu/api/access/datafile/10808409 "
             "(the field-level data dictionary CCC's Harvard Dataverse "
             "publishes; the current Phase 3 dataset carries a renamed but "
             "equivalent set of fields, documented instead in 'CCC Coding "
             "Guidelines Phase 3 2025.docx', "
             "https://dataverse.harvard.edu/api/access/datafile/14059540)")

# --- US state/territory postal code -> ISO 3166-1 alpha-3 -------------------
# CCC's own coder-entered `state` column (not the Google-geocoded
# `resolved_state`, which carries known glitches for territories -- see the
# "Quirks" section of the README) holds the 2-letter USPS code for all 50
# states, DC, and 4 of the 5 inhabited US territories found in this release
# (AS, GU, PR, VI; no MP row in this release). 50 states + DC map to USA;
# the 4 territories map to their own ISO3 code.
ISO3_BY_STATE: dict[str, str] = {
    "AS": "ASM", "GU": "GUM", "PR": "PRI", "VI": "VIR",
}

# Explicit CSV column types, read rather than sniffed. DuckDB's sampler
# (sample_size default 20,480) guesses DOUBLE for participant_deaths from
# the rows it samples, then fails on row 27,277's free-text value ("some
# reports mentioned that the vigil was fully reassembled shortly after
# being dismantled by police") once the full file is read -- a producer
# data-entry error in that column, not a parsing bug this catalog can fix.
# Declaring every column's type explicitly, the same move
# ucdp_common.CSV_TYPES makes for the identical class of problem, means the
# read always succeeds and participant_deaths/police_deaths stay VARCHAR so
# that quirk is visible in the data rather than crashing the build.
CSV_TYPES: dict[str, str] = {
    "date": "DATE", "locality": "VARCHAR", "state": "VARCHAR",
    "resolved_locality": "VARCHAR", "resolved_state": "VARCHAR",
    "resolved_county": "VARCHAR", "fips_code": "VARCHAR",
    "lat": "DOUBLE", "lon": "DOUBLE", "location": "VARCHAR", "title": "VARCHAR",
    "event_type": "VARCHAR", "organizations": "VARCHAR", "participants": "VARCHAR",
    "notables": "VARCHAR", "targets": "VARCHAR", "claims_summary": "VARCHAR",
    "claims_verbatim": "VARCHAR", "issue_tags_summary": "VARCHAR",
    "issue_tags_verbatim": "VARCHAR", "issues": "VARCHAR", "valence": "BIGINT",
    "conf": "BIGINT", "macroevent": "VARCHAR", "online": "BIGINT",
    "size_text": "VARCHAR", "size_low": "DOUBLE", "size_high": "DOUBLE",
    "size_mean": "DOUBLE", "size_cat": "BIGINT", "participant_measures": "VARCHAR",
    "police_measures": "VARCHAR", "participant_injuries": "VARCHAR",
    "police_injuries": "VARCHAR", "arrests": "VARCHAR", "property_damage": "VARCHAR",
    "arrests_any": "BIGINT", "participant_casualties_any": "BIGINT",
    "police_casualties_any": "BIGINT", "property_damage_any": "BIGINT",
    "participant_deaths": "VARCHAR", "police_deaths": "VARCHAR",
    "repeater": "BIGINT", "notes": "VARCHAR",
}
for _i in range(1, 31):
    CSV_TYPES[f"source{_i}"] = "VARCHAR"

VALENCE_LABEL = {0: "other/neither", 1: "left-wing", 2: "right-wing"}
SIZE_CAT_LABEL = {0: "unknown", 1: "1-99", 2: "100-999",
                   3: "1,000-9,999", 4: "10,000+"}

# Columns copied verbatim from the Phase 3 CSV. Every description below is
# quoted or closely paraphrased from DATA_DICT (Phase 2 names, where a
# Phase 3 column keeps the same meaning under a new name, the rename is
# noted) or the Phase 3 Coding Guidelines, except where marked otherwise.
RAW_COLUMNS: list[dict] = [
    {"name": "date", "type": "date",
     "description": "Date of event. When an event spans multiple days, each day is captured as a separate record."},
    {"name": "locality", "type": "varchar",
     "description": ("Name of the locality (city or town) in which the "
                      "event took place, as the coder entered it. When the "
                      "event location is only given as a county, the "
                      "county seat is recorded. An online event is "
                      "associated with a locality if organizers give one, "
                      "or the state capital if described as statewide, or "
                      "Washington DC if national or international.")},
    {"name": "state", "type": "varchar",
     "description": ("Two-letter USPS postal abbreviation for the state or "
                      "US territory in which the event took place, as the "
                      "coder entered it. This catalog's `iso3` is built "
                      "from this column, not from `resolved_state` (see "
                      "the README quirk on `resolved_state`'s known "
                      "glitches).")},
    {"name": "resolved_locality", "type": "varchar",
     "description": "Name of the locality, as resolved by running `locality`/`state` through the Google Maps Geocoding API."},
    {"name": "resolved_state", "type": "varchar",
     "description": ("Postal abbreviation of the state or territory, as "
                      "resolved by the Google Maps Geocoding API. Carries "
                      "known glitches for US territories in this release "
                      "(e.g. a Puerto Rico locality resolving to a city "
                      "name such as 'San Juan' or 'Mayagüez' here instead "
                      "of 'PR', and 1 occurrence each of mismatched "
                      "character encoding for 'Mayagüez'): use `state`, "
                      "not this column, for anything that needs a clean "
                      "2-letter code.")},
    {"name": "resolved_county", "type": "varchar",
     "description": "Name of the county in which the event occurred, as resolved by the Google Maps Geocoding API."},
    {"name": "fips_code", "type": "varchar",
     "description": ("5-digit FIPS code for the county (or LA parish, AK "
                      "borough, independent city, DC, or US territory). "
                      "Kept as text so a leading zero is not dropped.")},
    {"name": "location", "type": "varchar",
     "description": ("Where available, additional detail on where within "
                      "the locality the action took place: a street "
                      "address, an intersection, a landmark, or the name "
                      "of a school or institution. Phase 3's renamed "
                      "equivalent of Phase 2's `location_detail`. This is "
                      "text only: see the module docstring and `lat`/`lon` "
                      "below for why this catalog does not geocode from "
                      "it.")},
    {"name": "title", "type": "varchar",
     "description": "Title of the action when one is given, usually from a flyer or announcement."},
    {"name": "event_type", "type": "varchar",
     "description": ("Form(s) the event took (e.g. demonstration, march, "
                      "rally, strike, counter-protest, sit-in, vigil, "
                      "civil disobedience), semicolon-separated when more "
                      "than one applies. See CCC's Phase 3 Coding "
                      "Guidelines for the full list of labels.")},
    {"name": "organizations", "type": "varchar",
     "description": "Semicolon-separated name(s) of organization(s) that participated in or organized the event."},
    {"name": "participants", "type": "varchar",
     "description": "Semicolon-separated text descriptors of participants (e.g. 'students; faculty; staff'), usually from press reports."},
    {"name": "notables", "type": "varchar",
     "description": "Semicolon-separated names of notable individuals who participated, with an official title where relevant."},
    {"name": "targets", "type": "varchar",
     "description": "Semicolon-separated institution(s) or individual(s) at whom protesters' demands or claims are directed."},
    {"name": "claims_summary", "type": "varchar",
     "description": ("Coder's summary phrase(s) of the event's main "
                      "claims or demands, beginning with 'for', 'against' "
                      "or 'in [action] [of/with/for]'.")},
    {"name": "claims_verbatim", "type": "varchar",
     "description": ("Verbatim text captured from signs, banners, "
                      "t-shirts, flags, chants or shouts at the event, "
                      "comma-separated. Generated programmatically from a "
                      "combined claims field, so occasional errors of "
                      "omission or commission occur.")},
    {"name": "issue_tags_summary", "type": "varchar",
     "description": "Semicolon-separated political-issue tags attached by running regular expressions over `claims_summary`."},
    {"name": "issue_tags_verbatim", "type": "varchar",
     "description": "Semicolon-separated political-issue tags attached by running regular expressions over `claims_verbatim`."},
    {"name": "issues", "type": "varchar",
     "description": ("Semicolon-separated political-issue tags, the "
                      "concatenation of `issue_tags_summary` and "
                      "`issue_tags_verbatim`. Phase 3's apparent rename of "
                      "Phase 2's `issue_tags` column, inferred from the "
                      "parallel field names and Phase 2's documented rule "
                      "for building it; not restated verbatim in the "
                      "Phase 3 guidelines read for this build.")},
    {"name": "valence", "type": "bigint",
     "description": "Coder's judgment of the political orientation of the event's participants: 2 right-wing, 1 left-wing, 0 other/neither. See `valence_label`."},
    {"name": "conf", "type": "bigint",
     "description": ("1 when a coder has seen a report confirming the "
                      "event actually occurred (as opposed to only a "
                      "report that it was planned or announced in "
                      "advance); NULL (blank in the source) otherwise. A "
                      "small number of rows (20 in this release) hold a "
                      "literal 0, which CCC's Phase 3 guidelines do not "
                      "explain; this catalog keeps the value as published "
                      "rather than reinterpreting it.")},
    {"name": "macroevent", "type": "varchar",
     "description": ("Unique id linking a counter-protest (or "
                      "counter-protests) to the event it countered, "
                      "composed of a date, a location, and a brief "
                      "descriptor, hyphen-separated (e.g. "
                      "'20220624-phoenix-abortion'). NULL when not "
                      "relevant.")},
    {"name": "online", "type": "bigint",
     "description": "1 for an online-only event, 0 for in-person. Generated from location and event-type information in the source data."},
    {"name": "size_text", "type": "varchar",
     "description": "Words or phrases journalists or eyewitnesses used to describe crowd size (e.g. 'more than 100', 'dozens'), or the source type when only that is known ('count pic', 'count vid', 'count FB', 'eyewitness')."},
    {"name": "size_low", "type": "double",
     "description": "Lowest crowd-size estimate, converted from `size_text` by CCC's own fixed rules (e.g. 'hundreds' becomes 200, 'several' becomes 3). NULL where unknown."},
    {"name": "size_high", "type": "double",
     "description": "Highest crowd-size estimate, converted from `size_text` by the same rules as `size_low`. NULL where unknown."},
    {"name": "size_mean", "type": "double",
     "description": "Average of `size_low` and `size_high`, rounded up. NULL where unknown."},
    {"name": "size_cat", "type": "bigint",
     "description": "Ordered order-of-magnitude category derived from `size_mean`: 0 unknown, 1 1-99, 2 100-999, 3 1,000-9,999, 4 10,000+. See `size_cat_label`."},
    {"name": "participant_measures", "type": "varchar",
     "description": "Text describing notable actions taken by protest participants, including interactions with police or counter-protesters."},
    {"name": "police_measures", "type": "varchar",
     "description": "Text describing the presence of, and notable actions taken by, police in response to the event."},
    {"name": "participant_injuries", "type": "varchar",
     "description": ("Count of participants reportedly injured, or an "
                      "ambiguous phrase ('unspecified', 'more than 3') "
                      "where no exact count was reported. A few rows carry "
                      "a longer free-text note instead of a count or a "
                      "recognized phrase (a producer data-entry pattern "
                      "also seen in `police_injuries`, `participant_deaths` "
                      "and `police_deaths`); kept as published.")},
    {"name": "police_injuries", "type": "varchar",
     "description": "Count of police or law-enforcement officers reportedly injured, or an ambiguous phrase, with the same free-text quirk noted under `participant_injuries`."},
    {"name": "arrests", "type": "varchar",
     "description": "Count of participants reportedly arrested or detained, or an ambiguous phrase ('more than 5', 'unclear') where no exact count was reported."},
    {"name": "property_damage", "type": "varchar",
     "description": "Text briefly describing any property damage protesters reportedly caused (e.g. 'graffiti', 'toppled statue')."},
    {"name": "arrests_any", "type": "bigint", "description": "1 if any arrests occurred, 0 otherwise. Derived by CCC from `arrests`."},
    {"name": "participant_casualties_any", "type": "bigint",
     "description": ("1 if any participant casualty (injury or death) was "
                      "reportedly associated with the event, 0 otherwise. "
                      "Phase 3's apparent rename of Phase 2's "
                      "`injuries_crowd_any`, inferred from the parallel "
                      "field name and position; not restated verbatim in "
                      "the Phase 3 guidelines read for this build.")},
    {"name": "police_casualties_any", "type": "bigint",
     "description": ("1 if any police casualty (injury or death) was "
                      "reportedly associated with the event, 0 otherwise. "
                      "Phase 3's apparent rename of Phase 2's "
                      "`injuries_police_any`, inferred the same way as "
                      "`participant_casualties_any`.")},
    {"name": "property_damage_any", "type": "bigint", "description": "1 if protesters reportedly caused any property damage, 0 otherwise. Derived by CCC from `property_damage`."},
    {"name": "participant_deaths", "type": "varchar",
     "description": ("Reported count of participants who died as a result "
                      "of participating (natural causes during the event, "
                      "or death caused by police or counter-protesters). "
                      "Kept as text, not cast to a number: a small number "
                      "of rows in this release (12) hold non-numeric "
                      "free text here instead of a count (e.g. a stray "
                      "narrative sentence, or the single word "
                      "'bookmark'), a producer data-entry quirk this "
                      "catalog does not attempt to correct. This "
                      "collection's derived `fatalities` column sums only "
                      "the rows where this field parses as a number; see "
                      "the README.")},
    {"name": "police_deaths", "type": "varchar",
     "description": "Reported count of police officers who died while policing the event. Same free-text quirk as `participant_deaths` (1 row in this release)."},
    {"name": "repeater", "type": "bigint",
     "description": "1 when the event is part of a recurring series CCC tracks (added to the dataset in July 2026); NULL (blank in the source) otherwise."},
    {"name": "notes", "type": "varchar", "description": "Any additional free-text information the coder chose to capture."},
]
for _i in range(1, 31):
    RAW_COLUMNS.append({
        "name": f"source{_i}", "type": "varchar",
        "description": (f"URL of source {_i}, or a short description where the "
                         f"source is not a web page (e.g. 'eyewitness', "
                         f"'correspondence'). NULL where fewer than {_i} "
                         f"sources are recorded for the row.")})

DERIVED_COLUMNS: list[dict] = [
    {"name": "event_id", "type": "varchar",
     "description": ("Derived. This collection's event key: "
                      "'crowd-counting-consortium-' plus a 6-digit "
                      "sequential number assigned at build time, in a "
                      "fixed sort order (`date`, `locality`, `state`, "
                      "`lat`, `lon`, `title`). CCC publishes no row-level "
                      "id of its own. Because the number comes from a sort "
                      "order, not a producer key, it is not guaranteed "
                      "stable across a rebuild that picks up a revised CCC "
                      "file: do not treat it as a permanent foreign key "
                      "the way UCDP's `event_id` is. A composite of "
                      "`date`, `location` and `title` is a steadier match "
                      "key across rebuilds.")},
    {"name": "event_date", "type": "date",
     "description": "Derived. Alias of `date`. The shared conflict-events core date column."},
    {"name": "iso3", "type": "varchar",
     "description": ("Derived. ISO 3166-1 alpha-3 code built from `state` "
                      "(not `resolved_state`; see its quirk note): 'USA' "
                      "for all 50 states and DC, or the territory's own "
                      "code for American Samoa, Guam, Puerto Rico and the "
                      "US Virgin Islands. The shared conflict-events core "
                      "country column.")},
    {"name": "geo_precision", "type": "varchar",
     "description": ("Derived. Always 'locality' in this collection: "
                      "CCC's own Phase 2 Data Dictionary states that "
                      "`lat`/`lon` are 'resolved by Google Maps Geocoding "
                      "API' from 'the name of the city or town', 'not "
                      "based on address or landmark-level information "
                      "where that is given' -- even when `location` "
                      "carries a specific address or landmark. This "
                      "catalog does not geocode any more precisely than "
                      "CCC's own coordinate, so no row here is ever "
                      "'exact'. The shared conflict-events core precision "
                      "column.")},
    {"name": "fatalities", "type": "bigint",
     "description": ("Derived. `participant_deaths` plus `police_deaths`, "
                      "each read as a number where it parses and as 0 "
                      "otherwise (see those 2 columns' free-text quirk). "
                      "The shared conflict-events core fatality column. "
                      "Because a handful of rows hold unparseable free "
                      "text instead of a real count in one of those 2 "
                      "source columns, `fatalities` can undercount a row "
                      "whose true death count CCC recorded only as text; "
                      "see the README for the exact row count affected.")},
    {"name": "source_url", "type": "varchar",
     "description": ("Derived. Alias of `source1`. The shared "
                      "conflict-events core source column. Not always a "
                      "URL: CCC's own `source_n` definition allows a short "
                      "description ('eyewitness', 'correspondence') where "
                      "the source is not a web page.")},
    {"name": "valence_label", "type": "varchar",
     "description": "Derived. The short label for this row's `valence` code: 'left-wing', 'right-wing' or 'other/neither'."},
    {"name": "size_cat_label", "type": "varchar",
     "description": "Derived. The short label for this row's `size_cat` code: 'unknown', '1-99', '100-999', '1,000-9,999' or '10,000+'."},
    {"name": "geometry", "type": "geometry",
     "description": ("Derived. Point in CRS84 (longitude, latitude), built "
                      "from `lat`/`lon`. NULL for the small number of rows "
                      "(2 in this release) where CCC itself has no "
                      "coordinate.")},
]

COLUMNS = RAW_COLUMNS + DERIVED_COLUMNS

# Properties the tiles carry. Keep this small: every property is copied
# into every tile. These are the fields the styles paint by, plus a few a
# popup needs.
TILE_PROPS = ["event_type", "valence_label", "size_cat_label", "fatalities",
              "geo_precision", "arrests_any", "property_damage_any", "online",
              "event_date", "state", "event_id"]


def _sql_str(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


def convert(csv_path: Path) -> dict:
    """Read the CCC CSV, add the shared core plus the 2 label columns,
    Hilbert-sort and write GeoParquet 2.0 through osintcommon.gpio_sort.
    """
    import duckdb
    import geopandas as gpd
    from shapely.geometry import Point

    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    types_literal = "{" + ", ".join(f"{_sql_str(c)}: {_sql_str(t)}"
                                     for c, t in CSV_TYPES.items()) + "}"
    iso3_case = "CASE state " + " ".join(
        f"WHEN {_sql_str(k)} THEN {_sql_str(v)}" for k, v in ISO3_BY_STATE.items()
    ) + " ELSE 'USA' END"
    valence_case = "CASE valence " + " ".join(
        f"WHEN {k} THEN {_sql_str(v)}" for k, v in VALENCE_LABEL.items()) + " END"
    size_cat_case = "CASE size_cat " + " ".join(
        f"WHEN {k} THEN {_sql_str(v)}" for k, v in SIZE_CAT_LABEL.items()) + " END"

    query = f"""
        SELECT raw.*,
               {_sql_str(CID + '-')} ||
                   lpad(CAST(row_number() OVER (
                       ORDER BY date, locality, state, lat, lon, title) AS VARCHAR),
                       6, '0') AS event_id,
               date AS event_date,
               {iso3_case} AS iso3,
               'locality' AS geo_precision,
               CAST(coalesce(try_cast(participant_deaths AS DOUBLE), 0)
                    + coalesce(try_cast(police_deaths AS DOUBLE), 0) AS BIGINT)
                   AS fatalities,
               source1 AS source_url,
               {valence_case} AS valence_label,
               {size_cat_case} AS size_cat_label
        FROM read_csv({_sql_str(str(csv_path))}, nullstr=['NA'], types={types_literal}) raw
    """
    df = con.execute(query).df()
    con.close()

    # DuckDB's .df() turns a DATE column into pandas datetime64 (midnight
    # timestamps); cast to Python date objects so pyarrow stores event_date
    # (and date) as real date32 columns, the same move ucdp_common.convert()
    # makes and for the same reason.
    df["date"] = df["date"].dt.date
    df["event_date"] = df["event_date"].dt.date

    geoms = [None if (lon is None or lat is None) else Point(lon, lat)
             for lon, lat in zip(df["lon"], df["lat"])]
    gdf = gpd.GeoDataFrame(df, geometry=geoms, crs="OGC:CRS84")

    out_dir = mc.publish_dir(CID)
    out_dir.mkdir(parents=True, exist_ok=True)
    final = out_dir / f"{CID}.parquet"
    tmp_dir = mc.tmp_dir(CID)
    unsorted = tmp_dir / f"{CID}-unsorted.parquet"
    gdf.to_parquet(unsorted)
    check = mc.gpio_sort(unsorted, final)
    unsorted.unlink(missing_ok=True)

    return {"path": final, "rows": len(gdf),
            "with_geometry": int(gdf.geometry.notna().sum()), "check": check}


def profile(path: Path) -> dict:
    """Numbers the docs quote. Every one comes from this query."""
    import duckdb

    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n,
               count(geometry) AS with_geom,
               count(DISTINCT state) AS states,
               min(event_date) AS min_date,
               max(event_date) AS max_date,
               sum(fatalities) AS total_fatalities,
               count(*) FILTER (WHERE fatalities > 0) AS fatal_rows
        FROM ({q})""").fetchone()
    bbox = con.execute(f"""
        SELECT min(ST_X(geometry)), min(ST_Y(geometry)),
               max(ST_X(geometry)), max(ST_Y(geometry))
        FROM ({q}) WHERE geometry IS NOT NULL""").fetchone()
    valence = con.execute(f"""
        SELECT valence_label, count(*) FROM ({q})
        GROUP BY 1 ORDER BY 2 DESC""").fetchall()
    size_cat = con.execute(f"""
        SELECT size_cat_label, size_cat, count(*) FROM ({q})
        GROUP BY 1, 2 ORDER BY 2""").fetchall()
    top_states = con.execute(f"""
        SELECT state, count(*) AS n FROM ({q})
        GROUP BY 1 ORDER BY n DESC LIMIT 8""").fetchall()
    bad_deaths = con.execute(f"""
        SELECT count(*) FROM ({q})
        WHERE (participant_deaths IS NOT NULL
               AND try_cast(participant_deaths AS DOUBLE) IS NULL)
           OR (police_deaths IS NOT NULL
               AND try_cast(police_deaths AS DOUBLE) IS NULL)""").fetchone()[0]
    no_coord = con.execute(f"SELECT count(*) FROM ({q}) WHERE geometry IS NULL").fetchone()[0]
    online_n = con.execute(f"SELECT count(*) FROM ({q}) WHERE online = 1").fetchone()[0]
    con.close()
    return {"n": row[0], "with_geom": row[1], "states": row[2],
            "min_date": row[3], "max_date": row[4],
            "total_fatalities": row[5], "fatal_rows": row[6],
            "bbox": list(bbox), "valence": valence, "size_cat": size_cat,
            "top_states": top_states, "bad_deaths": bad_deaths,
            "no_coord": no_coord, "online_n": online_n}


def tile(parquet: Path, pmtiles: Path, p: dict) -> dict:
    """Tile the points. osintcommon applies the catalog's point defaults."""
    t = mc.tylertoo(
        parquet, pmtiles, layer=CID,
        name="Crowd Counting Consortium (CCC) U.S. protest events",
        description=(f"{p['n']:,} US protest events, "
                      f"{p['min_date']} to {p['max_date']}"),
        attribution=mc.entry(CID).get("attribution") or "Crowd Counting Consortium",
        include=TILE_PROPS)
    mc.log(CID, f"pmtiles {pmtiles.stat().st_size:,} bytes "
                f"z{t['zmin']}-{t['zmax']}, largest tile {t['max_tile_bytes']:,} bytes")
    return t


def write_styles(parquet: Path, pmtiles: Path, p: dict) -> list[dict]:
    """5 styles. Every class list and every band comes from the built file."""
    cdir = mc.catalog_dir(CID)
    attribution = mc.entry(CID).get("attribution") or "Crowd Counting Consortium"

    def doc(name, layers):
        return mc.style_doc(CID, pmtiles.name, name, layers, attribution)

    # Valence, the default: political orientation is the first question a
    # reader of US protest data asks. 3 classes, ordered other/left/right
    # so the ramp reads left to right like the political spectrum it names.
    valence_order = ["other/neither", "left-wing", "right-wing"]
    present_valence = {v for v, _ in st.classes(parquet, "valence_label")}
    valence_pairs = list(zip([v for v in valence_order if v in present_valence],
                             st.ramp(CID, len(present_valence))))

    # Event type. Hundreds of semicolon-joined combinations exist (see the
    # README); only the 10 largest get their own colour, the same
    # osint_styles.classes(limit=10) pattern build_gur-vessels.py uses for
    # `flag_current`. Every other combination falls back to gray.
    event_types = st.classes(parquet, "event_type", limit=10)
    event_type_pairs = list(zip([v for v, _ in event_types], st.ramp(CID, len(event_types))))

    # Crowd size category. An ordered scale (unknown, then 4 increasing
    # order-of-magnitude bands), so the ramp runs light (unknown/small) to
    # dark (largest).
    size_order = ["unknown", "1-99", "100-999", "1,000-9,999", "10,000+"]
    present_size = {v for v, _ in st.classes(parquet, "size_cat_label")}
    size_pairs = list(zip([v for v in size_order if v in present_size],
                          st.ramp(CID, len(present_size))))

    # Property damage. A binary real column (property_damage_any), not a
    # SQL expression: 2 classes.
    damage_pairs = [(1, "#7f2704"), (0, "#fdd0a2")]

    styles = {
        "valence.json": doc(
            "Events by political valence",
            st.circles(CID, mc.match("valence_label", valence_pairs),
                        layer_id="valence")),
        "event-type.json": doc(
            "Events by the 10 largest event types",
            st.circles(CID, mc.match("event_type", event_type_pairs),
                        layer_id="event-type")),
        "crowd-size.json": doc(
            "Events by crowd size",
            st.circles(CID, mc.match("size_cat_label", size_pairs),
                        layer_id="crowd-size")),
        "property-damage.json": doc(
            "Events with reported property damage",
            st.circles(CID, mc.match("property_damage_any", damage_pairs, fallback="#fdd0a2"),
                        layer_id="property-damage")),
    }

    # Fatalities. Only {p['fatal_rows']} of {p['n']:,} rows carry any
    # (US protests rarely kill), but the catalog's convention reserves red
    # for fatalities and destruction, so this style still exists, built
    # from whatever bands the file actually holds.
    fat_edges = st.nonempty_bands(parquet, "fatalities", [1])
    if fat_edges:
        import ucdp_styles as us  # local import: only this style needs it
        fat_colours = us.red_steps(len(fat_edges) + 1)
        styles["fatalities.json"] = doc(
            "Events by fatalities",
            st.circles(CID, mc.step("fatalities", fat_colours[0],
                                     list(zip(fat_edges, fat_colours[1:]))),
                        layer_id="fatalities"))

    mc.write_style_files(cdir, styles)

    titles = {
        "valence.json": ("Political valence", True,
                          "Colour by `valence_label`: left-wing, right-wing "
                          "or other/neither, CCC's own coder judgment. The "
                          "default: it is the first reading of US protest "
                          "data a reader asks for."),
        "event-type.json": ("Event type", False,
                              "Colour by `event_type`, the 10 largest of "
                              "the many semicolon-joined combinations CCC "
                              "records (demonstration, march, rally, "
                              "strike and more). Every other combination "
                              "falls back to gray."),
        "crowd-size.json": ("Crowd size", False,
                              "Colour by `size_cat_label`, CCC's own "
                              "order-of-magnitude crowd-size category."),
        "property-damage.json": ("Property damage", False,
                                   "Colour by `property_damage_any`: "
                                   "whether protesters reportedly caused "
                                   "any property damage."),
    }
    if "fatalities.json" in styles:
        titles["fatalities.json"] = (
            "Fatalities", False,
            "Colour by the derived `fatalities` column. Red, this "
            "catalog's palette reserves it for fatalities and destruction "
            f"only. Only {p['fatal_rows']} of {p['n']:,} rows carry any.")

    return [{"file": fn, "title": ttl, "default": dflt, "description": desc}
            for fn, (ttl, dflt, desc) in titles.items()]


def main() -> int:
    t = mc.entry(CID)
    url = t["source_assets"][0]["href"]
    version = t["release"].split(",")[0]  # e.g. "Phase 3, 2025-" -> "Phase 3"

    src_dir = mc.source_dir(CID)
    csv_path = src_dir / Path(url).name
    mc.download(url, csv_path)
    mc.log(CID, f"downloaded {csv_path.name} ({csv_path.stat().st_size:,} bytes)")

    built = convert(csv_path)
    p = profile(built["path"])
    mc.log(CID, f"{p['n']:,} events, {p['with_geom']:,} located, "
                f"{p['states']} states/territories")

    valence_md = ", ".join(f"{v} ({n:,})" for v, n in p["valence"])
    size_md = ", ".join(f"`{lbl}` ({n:,})" for lbl, _code, n in p["size_cat"])
    top_states_md = ", ".join(f"{s} ({n:,})" for s, n in p["top_states"])

    pmtiles = built["path"].with_suffix(".pmtiles")
    tiles = tile(built["path"], pmtiles, p)
    styles = write_styles(built["path"], pmtiles, p)

    mc.write_collection(
        collection_id=CID,
        title="Crowd Counting Consortium (CCC) U.S. protest events",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"One row per US protest event (demonstration, march, rally, "
            f"strike, counter-protest and similar actions) recorded by the "
            f"Crowd Counting Consortium's current (Phase 3, 2025-) data, "
            f"{p['n']:,} events across {p['states']} states and "
            f"territories, {p['min_date']} to {p['max_date']}. Coordinates "
            f"are a city/town centroid, never a street address or "
            f"landmark, even where the `location` column names one (see "
            f"the README). Every row carries CCC's own columns plus this "
            f"catalog's shared conflict-events core: `event_id`, "
            f"`event_date`, `iso3`, `geo_precision` (always `locality`), "
            f"`fatalities` and `source_url`. Positions and details are as "
            f"reported and this catalog has not verified them."
        ),
        keywords=["protest", "demonstration", "United States", "civil unrest",
                   "crowd counting consortium", mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=(f"{p['min_date']}T00:00:00Z", f"{p['max_date']}T00:00:00Z"),
        row_count=p["n"],
        columns=COLUMNS,
        data_path=built["path"],
        data_title=f"Crowd Counting Consortium {version} ({p['n']:,} rows)",
        pmtiles_path=pmtiles,
        pmtiles_title=f"Crowd Counting Consortium, vector tiles (z{tiles['zmin']}-{tiles['zmax']})",
        styles=styles,
        primary_geometry="geometry",
    )

    body = f"""## What a row is

One row per US protest event CCC recorded in its current (Phase 3, 2025-)
Harvard Dataverse dataset. CCC also publishes 2 earlier period datasets,
2017-2020 and 2021-2024, as separate Dataverse records this collection
does not read.

## Coverage

| Measure | Value |
|---|---|
| Events | {p['n']:,} |
| With a position | {p['with_geom']:,} ({p['no_coord']} row(s) carry no coordinate) |
| States and territories | {p['states']} |
| Date range | {p['min_date']} to {p['max_date']} |
| Online-only events | {p['online_n']:,} |
| Total fatalities (derived, summed) | {p['total_fatalities']:,}, in {p['fatal_rows']} row(s) |

By political valence: {valence_md}.

By crowd-size category: {size_md}.

States and territories with the most events: {top_states_md}.

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Coordinates are a locality centroid, never an address

{DATA_DICT} documents `lat`/`lon` as "Latitude [or Longitude] of locality
in which the event took place, as resolved by Google Maps Geocoding API.
Note that this is not based on address or landmark-level information
where that is given, only on the name of the city or town." The `location`
column frequently carries a specific street address, intersection or
landmark (CCC's own Phase 3 Coding Guidelines instruct coders to record
one where available), but the coordinate behind it is only ever the city
or town. This catalog's AGENTS.md rule against geocoding more precisely
than the producer applies directly: `geo_precision` is `locality` for
every row in this collection, and this catalog has not attempted to
geocode `location` into a sharper point.

## Quirks

- **No producer row id.** CCC publishes no stable per-row identifier.
  `event_id` is a sequential number this catalog assigns in a fixed sort
  order at build time; see its column description for exactly what that
  means for a rebuild.
- **`resolved_state` has known geocoding glitches**, confirmed in this
  release: some Puerto Rico and US Virgin Islands rows resolve to a city
  name ('San Juan', 'Mayagüez', 'St Croix', 'St John', 'St Thomas')
  instead of a 2-letter state/territory code, and 1 Puerto Rico locality
  appears with 2 different character encodings of the same name across
  different rows. This catalog's `iso3` is built from the coder-entered
  `state` column instead, which is clean.
- **`participant_deaths` and `police_deaths` hold free text in a handful
  of rows.** {p['bad_deaths']} row(s) in this release carry a non-numeric
  value in one of those 2 columns (an apparent producer data-entry error:
  a stray narrative sentence, or in 1 case the single word "bookmark",
  rather than a death count). This catalog's derived `fatalities` column
  treats such a value as 0, the same as a true absence of reported deaths;
  it does not guess a number from free text. A query that needs certainty
  here should read `participant_deaths`/`police_deaths` directly and
  check for a value that fails `TRY_CAST(... AS DOUBLE)`.
- **`arrests`, `participant_injuries`, `police_injuries` and
  `property_damage` are text, not numbers**, because CCC itself records
  an exact count, an ambiguous phrase ("more than 5", "unspecified"), or
  occasionally a longer free-text note in each of these.
- **`source_url` is not always a URL.** It aliases `source1`, and CCC's
  own convention allows a short description ("eyewitness",
  "correspondence") there instead of a web address.

## What this must not be used for

Do not use this collection to target anything or anyone. It records
reported protest events, including who organized them, who attended, and
what they were about. Positions are a locality centroid as CCC's own
geocoding produced it, not a verified address; this catalog has not
verified any position, participant count, organization name or claim.
`notables` can name a real, identifiable person who attended a protest
lawfully: do not use this collection for surveillance or harassment of
anyone it names.

## Licence

{mc.license_notice(CID)}

See the group README for what each licence class means.

## Where to fix the data

Errors in the event coding belong upstream, with the Crowd Counting
Consortium, through [ash.harvard.edu/programs/crowd-counting-consortium](https://ash.harvard.edu/programs/crowd-counting-consortium/).
A conversion error in this collection belongs in
[an issue]({mc.REPO}/issues) on this repository.

## Further reading

- [Crowd Counting Consortium program page](https://ash.harvard.edu/programs/crowd-counting-consortium/)
- [Harvard Dataverse record (Phase 3, 2025-)](https://doi.org/10.7910/DVN/RI9JFU)
- {DATA_DICT}
- Citation: {mc.citation(CID)}
"""
    mc.write_readme(CID, body)

    data = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    agents = f"""# {CID}

## Keys

- `event_id` is this catalog's own sequential id, not a producer key. See
  its column description in collection.json for exactly how it is built
  and why it is not stable across a rebuild.
- `macroevent`, where not NULL, links a counter-protest to the protest it
  countered: join 2 or more rows on this column directly.

## CRS and geometry

Geometry is a single Point per event in CRS84 (longitude, latitude), built
from `lat`/`lon`, a locality (city/town) centroid -- never an address or
landmark, even where `location` names one; see the README. {p['no_coord']}
row(s) in this release carry no coordinate at all and keep a NULL
geometry, per this catalog's "keep every source row" rule. The file is
GeoParquet 2.0, Hilbert-sorted, with a bbox covering column.

`gpio check all` on the published file: {built['check']}

## Quirks that change a query

- `geo_precision` is always `'locality'`: there is no `exact`-precision
  row to filter for in this collection.
- `fatalities` undercounts a row whose `participant_deaths` or
  `police_deaths` holds unparseable free text instead of a number
  ({p['bad_deaths']} row(s) in this release). Filter
  `try_cast(participant_deaths AS DOUBLE) IS NULL AND participant_deaths
  IS NOT NULL` (and the same for `police_deaths`) to find them directly.
- `iso3` is built from `state`, not `resolved_state`; the latter has known
  geocoding glitches for Puerto Rico and US Virgin Islands rows (see the
  README).
- `event_type`, `organizations`, `participants`, `notables`, `targets`,
  `issue_tags_summary`, `issue_tags_verbatim` and `issues` are
  semicolon-separated lists in a single VARCHAR column, not an array;
  split on `;` to iterate the individual values.

## Recipes

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
SET geometry_always_xy = true;
```

Reproduce every number in the README:

```sql
SELECT count(*) AS events,
       count(geometry) AS with_position,
       count(DISTINCT state) AS states,
       min(event_date) AS first_event,
       max(event_date) AS last_event,
       sum(fatalities) AS total_fatalities,
       count(*) FILTER (WHERE fatalities > 0) AS fatal_rows
FROM read_parquet('{data}');
```

Events by political valence:

```sql
SELECT valence_label, count(*) AS n
FROM read_parquet('{data}')
GROUP BY 1
ORDER BY n DESC;
```

Rows where `participant_deaths` or `police_deaths` holds non-numeric free
text, the exact quirk the README's "Quirks" section names:

```sql
SELECT event_id, event_date, locality, state, participant_deaths, police_deaths
FROM read_parquet('{data}')
WHERE (participant_deaths IS NOT NULL
       AND try_cast(participant_deaths AS DOUBLE) IS NULL)
   OR (police_deaths IS NOT NULL
       AND try_cast(police_deaths AS DOUBLE) IS NULL);
```

Use a degree box with `ST_Distance_Sphere` for a real distance join to a
point collection in this catalog: `ST_Distance_Spheroid` returns NaN in
duckdb-spatial and `ST_DWithin_Spheroid` is unusable. Label lon/lat
geometry `'OGC:CRS84'` in `ST_Transform`, never `'EPSG:4326'`, which swaps
the axes.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

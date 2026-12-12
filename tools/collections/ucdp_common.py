#!/usr/bin/env python3
"""Shared build steps for ucdp-ged, ucdp-candidate and
ucdp-violent-political-protest.

All 3 collections are UCDP Georeferenced Event Dataset (GED)-schema CSVs
from the Uppsala Conflict Data Program: GED 26.1 is the annual archive
(1989-2025, 49 raw columns); the Candidate feed carries the identical 49
columns for the current year, ahead of the next annual GED release; the
Violent Political Protest (VPP) GED carries the same 49 columns for UCDP's
4th, separately-defined category (violent political protest,
type_of_violence 4), 2011-2025. This module holds what all 3 builders
share: the UCDP country name -> ISO3 lookup, the where_prec -> catalog
geo_precision mapping (AGENTS.md "The shared event core"), the other
coded-column decoders, and the CSV-to-GeoParquet conversion through
osintcommon.gpio_sort.

Source: UCDP Georeferenced Event Dataset Codebook, Version 26.1
(https://ucdp.uu.se/downloads/ged/ged261.pdf), read 2026-12-11, plus the
UCDP VPP Dataset Codebook v.20.1
(https://ucdp.uu.se/downloads/vpp/vpp_codebook_v20_1.pdf, read 2026-12-11)
for the type_of_violence code 4 definition, which the main GED codebook
does not carry. Every mapping and decoded description below quotes or
closely paraphrases one of these 2 documents; the exact page/section is
named in each description. Verified against the real downloaded CSVs
(ged261-csv.zip -> GEDEvent_v26_1.csv, 417,968 rows, 0 null
latitude/longitude; GEDEvent_v26_0_10.csv, 2,418 rows, 0 null
latitude/longitude; GEDEvent_v26_1_4_1101_2512.csv, 1,429 rows, 0 null
latitude/longitude, every row type_of_violence 4).
"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import osintcommon as mc  # noqa: E402

CODEBOOK_URL = "https://ucdp.uu.se/downloads/ged/ged261.pdf"

# --- where_prec -> this catalog's geo_precision -----------------------------
# UCDP GED Codebook v26.1: the where_prec field definition (p.9-10) and
# section 5.4.2 "Geo-precision and its values" (p.23) give the same seven
# codes in slightly different wording; the field definition (shorter) is
# quoted below. geo_precision is this catalog's five-value core column
# (AGENTS.md "The shared event core": exact, locality, adm2, adm1, country).
# Codes 5 and 7 have no tier in that five-value scale: 5 is a linear feature
# or an informally-bounded polygon, finer than ADM1 but not a known point,
# district or province; 7 is an estimated position at sea or in the air,
# which is not an administrative precision at all. Both are carried as NULL
# rather than guessed, per the build brief.
WHERE_PREC: dict[int, tuple[str | None, str]] = {
    1: ("exact",
        "1: exact location of the event known and coded."),
    2: ("locality",
        "2: event occurred within at maximum 25 km radius around a known "
        "point. The coded point is the known point."),
    3: ("adm2",
        "3: only the second order administrative division where an event "
        "happened is known. That administrative division is coded with a "
        "point representing it (typically the centroid)."),
    4: ("adm1",
        "4: only the first order administrative division where an event "
        "happened is known. That administrative division is coded with a "
        "point representing it (typically the centroid)."),
    5: (None,
        "5: the only spatial reference for the event is neither a known "
        "point nor a known formal administrative division, but rather a "
        "linear feature (e.g. a long river, a border, a longer road or the "
        "line connecting two locations further afield than 25 km) or a "
        "fuzzy polygon without defined borders (informal regions, large "
        "radiuses etc.). A representation point is chosen for the feature "
        "and employed. geo_precision is NULL for this code: this catalog's "
        "five-value scale has no tier for a linear feature or a fuzzy "
        "polygon, so it is not guessed."),
    6: ("country",
        "6: only the country where the event took place in is known."),
    7: (None,
        "7: event in international waters or airspace. geo_precision is "
        "NULL for this code: it is not an administrative precision tier, "
        "so it is not guessed."),
}

# --- type_of_violence: UCDP's conflict types --------------------------------
# Short codes 1-3 from the GED Codebook v26.1 field dictionary (p.6), full
# definitions from Appendix 1 "UCDP definitions" (p.28-31), quoted. Code 4
# (violent political protest) is NOT in the main GED codebook's field
# dictionary (confirmed 2026-12-11: ged261.pdf p.6 lists only codes 1-3; no
# row in ucdp-ged 26.1's own 417,968 rows carries type_of_violence 4). It is
# a separate UCDP product, the Violent Political Protest (VPP) dataset,
# documented in its own codebook (UCDP VPP Dataset Codebook v.20.1,
# https://ucdp.uu.se/downloads/vpp/vpp_codebook_v20_1.pdf, read 2026-12-11,
# section 2 "Definition of Violent Political Protest"), whose definition is
# quoted below. UCDP's downloads page citation for GED 26.1 now reads
# "Organized violence 1989-2025, and violent political protests" (2026
# Journal of Peace Research article), so this dict carries code 4 too, ready
# for the day VPP rows are folded into the main GED release; as of this
# catalog's 26.1 mirror they are not.
# UCDP's codebook definition for each code. It goes in the column
# description in collection.json, which is where this catalog puts a long
# definition. It is too long for a legend or a popup.
TYPE_OF_VIOLENCE_DEF: dict[int, str] = {
    1: ('UCDP defines state-based armed conflict '
        'as "a contested incompatibility that concerns government and/or '
        'territory where the use of armed force between two parties, of '
        'which at least one is the government of a state, results in at '
        'least 25 battle-related deaths in a calendar year."'),
    2: ('UCDP defines a non-state conflict as "the '
        'use of armed force between two organized armed groups, neither of '
        'which is the government of a state, which results in at least 25 '
        'battle-related deaths in a year."'),
    3: ('UCDP defines one-sided violence as "the use '
        'of armed force by the government of a state or by a formally '
        'organized group against civilians" which results in at least 25 '
        'deaths. Extrajudicial killings in custody are excluded.'),
    4: ('UCDP defines a violent political protest as '
        '"a contested incompatibility that concerns government and/or '
        'territory where the use of armed force in civil protest between '
        'two parties, of which one is the government of a state and the '
        'other an informally organized protest group, results in at least '
        '25 deaths in one calendar year." (UCDP VPP Dataset Codebook '
        'v.20.1, section 2.) Civil protest is "a manifestation of active '
        'opposition that is non-military organized, including '
        'demonstrations, riots, boycotts, sit-ins, strikes, looting etc."; '
        'an informally organized protest group is "any group without a '
        'formally organized structure, which uses force in civil protest '
        'and that is organized around a common goal." VPP cases are '
        'mutually exclusive with UCDP\'s other 3 categories: not state-based '
        '(the protest group is not a formally organized armed actor), and '
        'not one-sided violence (the non-state actor here is armed, unlike '
        'a one-sided perpetrator-on-unarmed-civilians case).'),
}

# The short label that goes in the column. A legend shows one of these. The
# definitions above were in the column until 2026-12-11, and the value for
# code 1 was 294 characters, which no legend and no popup can show. Every
# other short label in this catalog reads like these, such as the
# geo_precision values exact, locality, adm1, adm2 and country.
TYPE_OF_VIOLENCE: dict[int, str] = {
    1: "state-based conflict",
    2: "non-state conflict",
    3: "one-sided violence",
    4: "violent political protest",
}

# --- event_clarity (p.11) ----------------------------------------------------
EVENT_CLARITY: dict[int, str] = {
    1: ('1 (high): for events where the reporting allows the coder to '
        'identify the event in full. That is, events where the individual '
        'happening is described by the original source in a sufficiently '
        'detailed way as to identify individual incidents, i.e. separate '
        'activities of fighting in a single location.'),
    2: ('2 (lower): for events where an aggregation of information was '
        'already made by the source material that is impossible to undo in '
        'the coding process. Such events are described by the original '
        'source only as aggregates (totals) of multiple separate activities '
        'of fighting spanning over a longer period than a single, clearly '
        'defined day.'),
}

# --- date_prec (p.10-11) -----------------------------------------------------
DATE_PREC: dict[int, str] = {
    1: "1: exact date of event is known.",
    2: "2: the date of the event is known only within a 2-6 day range.",
    3: "3: only the week of the event is known.",
    4: ("4: the date of the event is known only within an 8-30 day range or "
        "only the month when the event has taken place is known."),
    5: ("5: the date of the event is known only within a range longer than "
        "one month but not more than one calendar year."),
}

# --- country -> ISO 3166-1 alpha-3 ------------------------------------------
# UCDP's `country` field uses Gleditsch-and-Ward-style names, not current
# ISO short names, and keeps some historical names in parentheses (e.g.
# "DR Congo (Zaire)", "Myanmar (Burma)"). country_id is the Gleditsch and
# Ward numeric code, not an ISO code, so it is not usable for iso3 either.
# This dict is the full set of distinct `country` values found in the
# downloaded CSVs (126 in GED 26.1, all 48 in Candidate 26.0.10 are a
# subset; VPP 26.1.4's 31 countries added 1 new entry, Kazakhstan),
# hand-matched to ISO 3166-1 alpha-3 and checked against pycountry's
# alpha_3 registry. pycountry's own fuzzy name search was tried first and
# rejected: it mismatches at least one entry in this exact list ("Niger"
# fuzzy-matches "Nigeria"), so every code below was chosen and verified by
# hand rather than trusted from the fuzzy search.
ISO3_BY_COUNTRY: dict[str, str] = {
    "Afghanistan": "AFG", "Albania": "ALB", "Algeria": "DZA", "Angola": "AGO",
    "Argentina": "ARG", "Armenia": "ARM", "Australia": "AUS", "Austria": "AUT",
    "Azerbaijan": "AZE", "Bahrain": "BHR", "Bangladesh": "BGD", "Belgium": "BEL",
    "Benin": "BEN", "Bhutan": "BTN", "Bolivia": "BOL",
    "Bosnia-Herzegovina": "BIH", "Botswana": "BWA", "Brazil": "BRA",
    "Burkina Faso": "BFA", "Burundi": "BDI", "Cambodia (Kampuchea)": "KHM",
    "Cameroon": "CMR", "Canada": "CAN", "Central African Republic": "CAF",
    "Chad": "TCD", "China": "CHN", "Colombia": "COL", "Comoros": "COM",
    "Congo": "COG", "Costa Rica": "CRI", "Croatia": "HRV", "Cyprus": "CYP",
    "DR Congo (Zaire)": "COD", "Djibouti": "DJI", "Ecuador": "ECU",
    "Egypt": "EGY", "El Salvador": "SLV", "Eritrea": "ERI", "Ethiopia": "ETH",
    "France": "FRA", "Gambia": "GMB", "Georgia": "GEO", "Germany": "DEU",
    "Ghana": "GHA", "Guatemala": "GTM", "Guinea": "GIN",
    "Guinea-Bissau": "GNB", "Guyana": "GUY", "Haiti": "HTI",
    "Honduras": "HND", "India": "IND", "Indonesia": "IDN", "Iran": "IRN",
    "Iraq": "IRQ", "Israel": "ISR", "Italy": "ITA", "Ivory Coast": "CIV",
    "Jamaica": "JAM", "Jordan": "JOR", "Kazakhstan": "KAZ", "Kenya": "KEN",
    "Kingdom of eSwatini (Swaziland)": "SWZ", "Kuwait": "KWT",
    "Kyrgyzstan": "KGZ", "Laos": "LAO", "Lebanon": "LBN", "Lesotho": "LSO",
    "Liberia": "LBR", "Libya": "LBY", "Madagascar (Malagasy)": "MDG",
    "Malaysia": "MYS", "Mali": "MLI", "Malta": "MLT", "Mauritania": "MRT",
    "Mexico": "MEX", "Moldova": "MDA", "Morocco": "MAR", "Mozambique": "MOZ",
    "Myanmar (Burma)": "MMR", "Namibia": "NAM", "Nepal": "NPL",
    "Netherlands": "NLD", "Nicaragua": "NIC", "Niger": "NER", "Nigeria": "NGA",
    "North Macedonia": "MKD", "Pakistan": "PAK", "Panama": "PAN",
    "Papua New Guinea": "PNG", "Paraguay": "PRY", "Peru": "PER",
    "Philippines": "PHL", "Poland": "POL", "Qatar": "QAT", "Romania": "ROU",
    "Russia (Soviet Union)": "RUS", "Rwanda": "RWA", "Saudi Arabia": "SAU",
    "Senegal": "SEN", "Serbia (Yugoslavia)": "SRB", "Sierra Leone": "SLE",
    "Solomon Islands": "SLB", "Somalia": "SOM", "South Africa": "ZAF",
    "South Sudan": "SSD", "Spain": "ESP", "Sri Lanka": "LKA", "Sudan": "SDN",
    "Sweden": "SWE", "Syria": "SYR", "Tajikistan": "TJK", "Tanzania": "TZA",
    "Thailand": "THA", "Togo": "TGO", "Trinidad and Tobago": "TTO",
    "Tunisia": "TUN", "Turkey": "TUR", "Uganda": "UGA", "Ukraine": "UKR",
    "United Arab Emirates": "ARE", "United Kingdom": "GBR",
    "United States of America": "USA", "Uzbekistan": "UZB",
    "Venezuela": "VEN", "Yemen (North Yemen)": "YEM", "Zambia": "ZMB",
    "Zimbabwe (Rhodesia)": "ZWE",
}


# --- CSV column types, read explicitly rather than sniffed ----------------
# DuckDB's CSV sniffer samples the first 20,480 rows by default. On GED 26.1
# (417,968 rows) that sample never hits a multi-state coalition dyad, whose
# gwnoa/gwnob hold a semicolon-separated list of Gleditsch and Ward numbers
# (e.g. "2;200;900" for the Australia/UK/US side in dyad id 420, row id
# 121166, line 68339 of the CSV) rather than one number. The sniffer then
# guesses BIGINT for both columns and the read fails partway through the
# file. The codebook already states every column's type (field dictionary,
# p.5-11); this declares all 49 of them explicitly so no column is ever
# guessed from a sample, verified against both downloaded CSVs' real headers
# and the codebook's own type column. Two columns' real CSV representation
# differs from the codebook's stated type, both confirmed against the actual
# file rather than assumed: active_year is BOOLEAN ("true"/"false" text in
# the CSV), though the codebook's field dictionary calls it integer 1/0;
# date_start/date_end are TIMESTAMP, not plain DATE, because the real column
# carries a stamped "00:00:00.000" time even though the codebook calls both
# a "Date YYYY-MM-DD". The four legacy "_dset_id" columns are VARCHAR, not
# BIGINT: in the Candidate feed, a row still under review (code_status
# other than "Clear") can carry a placeholder like "XXX771" or "1-XXX771"
# in these fields instead of a number (seen in Candidate 26.0.10, id
# 649349, code_status "Check type of violence"); the sibling "_new_id"
# columns stayed numeric in every row checked, so those stay BIGINT.
CSV_TYPES: dict[str, str] = {
    "id": "BIGINT", "relid": "VARCHAR", "year": "BIGINT",
    "active_year": "BOOLEAN", "code_status": "VARCHAR",
    "type_of_violence": "BIGINT", "conflict_dset_id": "VARCHAR",
    "conflict_new_id": "BIGINT", "conflict_name": "VARCHAR",
    "dyad_dset_id": "VARCHAR", "dyad_new_id": "BIGINT", "dyad_name": "VARCHAR",
    "side_a_dset_id": "VARCHAR", "side_a_new_id": "BIGINT", "side_a": "VARCHAR",
    "side_b_dset_id": "VARCHAR", "side_b_new_id": "BIGINT", "side_b": "VARCHAR",
    "number_of_sources": "BIGINT", "source_article": "VARCHAR",
    "source_office": "VARCHAR", "source_date": "VARCHAR",
    "source_headline": "VARCHAR", "source_original": "VARCHAR",
    "where_prec": "BIGINT", "where_coordinates": "VARCHAR",
    "where_description": "VARCHAR", "adm_1": "VARCHAR", "adm_2": "VARCHAR",
    "latitude": "DOUBLE", "longitude": "DOUBLE", "geom_wkt": "VARCHAR",
    "priogrid_gid": "BIGINT", "country": "VARCHAR", "country_id": "BIGINT",
    "region": "VARCHAR", "event_clarity": "BIGINT", "date_prec": "BIGINT",
    "date_start": "TIMESTAMP", "date_end": "TIMESTAMP", "deaths_a": "BIGINT",
    "deaths_b": "BIGINT", "deaths_civilians": "BIGINT",
    "deaths_unknown": "BIGINT", "best": "BIGINT", "high": "BIGINT",
    "low": "BIGINT", "gwnoa": "VARCHAR", "gwnob": "VARCHAR",
}


def _sql_str(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


def _types_map_literal() -> str:
    return "{" + ", ".join(f"{_sql_str(c)}: {_sql_str(t)}" for c, t in CSV_TYPES.items()) + "}"


def _case(column: str, mapping: dict, pick) -> str:
    """A SQL CASE expression over `column`, `pick(value)` chosen per key."""
    whens = " ".join(f"WHEN {k} THEN {pick(v)}" for k, v in mapping.items())
    return f"CASE {column} {whens} END"


# --- download helpers --------------------------------------------------------
def download_zip_csv(url: str, dest_dir: Path) -> tuple[Path, Path]:
    """Download `url` (a zip with exactly one CSV) and extract that CSV.

    Returns (zip_path, csv_path). The zip is the mirrored source asset and
    stays on disk; the caller deletes csv_path once the Parquet is written
    (BUILDER_BRIEF environment note: the maintainer's disk is short).
    """
    zip_path = dest_dir / Path(url).name
    mc.download(url, zip_path)
    with zipfile.ZipFile(zip_path) as zf:
        members = [m for m in zf.namelist() if m.lower().endswith(".csv")]
        if len(members) != 1:
            raise SystemExit(f"expected exactly one CSV in {zip_path}, found {members}")
        zf.extract(members[0], dest_dir)
    return zip_path, dest_dir / members[0]


def convert(csv_path: Path, collection_id: str, ucdp_version: str) -> dict:
    """Read one UCDP GED-schema CSV, add the shared core and decoded columns,
    Hilbert-sort and write GeoParquet 2.0 through osintcommon.gpio_sort.

    Returns {"path", "rows", "with_geometry", "check", "unmapped_countries"}.
    Raises if any row's `country` has no entry in ISO3_BY_COUNTRY, rather
    than silently writing a NULL iso3 (AGENTS.md "Verify, do not assume").
    """
    import duckdb
    import geopandas as gpd
    from shapely.geometry import Point

    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    values = ", ".join(f"({_sql_str(c)}, {_sql_str(iso)})"
                        for c, iso in ISO3_BY_COUNTRY.items())
    con.execute(f"CREATE TEMP TABLE iso3_map AS "
                f"SELECT * FROM (VALUES {values}) AS t(country, iso3)")

    geo_precision_case = _case("where_prec", WHERE_PREC,
                                lambda v: "NULL" if v[0] is None else _sql_str(v[0]))
    where_prec_desc_case = _case("where_prec", WHERE_PREC, lambda v: _sql_str(v[1]))
    tov_desc_case = _case("type_of_violence", TYPE_OF_VIOLENCE, _sql_str)
    clarity_desc_case = _case("event_clarity", EVENT_CLARITY, _sql_str)
    dateprec_desc_case = _case("date_prec", DATE_PREC, _sql_str)
    prefix = _sql_str(collection_id + "-")

    query = f"""
        SELECT raw.*,
               {prefix} || CAST(id AS VARCHAR) AS event_id,
               CAST(date_start AS DATE) AS event_date,
               iso3_map.iso3 AS iso3,
               {geo_precision_case} AS geo_precision,
               {where_prec_desc_case} AS where_prec_desc,
               {tov_desc_case} AS type_of_violence_desc,
               {clarity_desc_case} AS event_clarity_desc,
               {dateprec_desc_case} AS date_prec_desc,
               best AS fatalities,
               CAST(NULL AS VARCHAR) AS source_url,
               {_sql_str(ucdp_version)} AS ucdp_version
        FROM read_csv({_sql_str(str(csv_path))}, types={_types_map_literal()}) raw
        LEFT JOIN iso3_map ON raw.country = iso3_map.country
    """
    df = con.execute(query).df()
    con.close()

    unmapped = sorted(df.loc[df["iso3"].isna(), "country"].dropna().unique().tolist())
    if unmapped:
        raise SystemExit(f"{collection_id}: no ISO3 mapping in ucdp_common.ISO3_BY_COUNTRY "
                          f"for: {unmapped}")

    # DuckDB's .df() turns a DATE column into pandas datetime64 (midnight
    # timestamps), since pandas has no bare date dtype; cast to Python date
    # objects so pyarrow stores event_date as a real date32 column, matching
    # its documented type in ucdp_columns.py, not a timestamp with a
    # redundant 00:00:00.
    df["event_date"] = df["event_date"].dt.date

    # The same class of bug as event_date above. source_url is NULL for every
    # UCDP row, because UCDP publishes no URL per event. DuckDB's .df() turns
    # an all-null VARCHAR into an all-NaN pandas column with no string dtype,
    # and pyarrow then wrote it as an INTEGER column. AGENTS.md documents
    # source_url as part of the shared event core, and all-conflict-events
    # unions this collection with gdelt-conflict-events, where the column is
    # VARCHAR. A union of INTEGER and VARCHAR fails or coerces badly. The
    # pandas "string" dtype maps to a pyarrow string even when every value is
    # missing, so the column keeps its documented type.
    df["source_url"] = df["source_url"].astype("string")

    geoms = [Point(lon, lat) for lon, lat in zip(df["longitude"], df["latitude"])]
    gdf = gpd.GeoDataFrame(df, geometry=geoms, crs="OGC:CRS84")

    out_dir = mc.publish_dir(collection_id)
    out_dir.mkdir(parents=True, exist_ok=True)
    final = out_dir / f"{collection_id}.parquet"
    tmp_dir = mc.tmp_dir(collection_id)
    unsorted = tmp_dir / f"{collection_id}-unsorted.parquet"
    gdf.to_parquet(unsorted)
    check = mc.gpio_sort(unsorted, final)
    unsorted.unlink(missing_ok=True)

    return {"path": final, "rows": len(gdf),
            "with_geometry": int(gdf.geometry.notna().sum()), "check": check,
            "unmapped_countries": unmapped}


def common_profile(path: Path) -> dict:
    """Numbers shared by both collections' docs, in one DuckDB pass.

    Each builder's own profile() calls this and adds whatever is specific
    to its own release.
    """
    import duckdb

    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n,
               count(geometry) AS with_geom,
               count(DISTINCT iso3) AS countries,
               CAST(min(event_date) AS DATE) AS min_date,
               CAST(max(event_date) AS DATE) AS max_date,
               sum(fatalities) AS total_fatalities,
               max(fatalities) AS max_fatalities,
               count(DISTINCT conflict_new_id) AS conflicts
        FROM ({q})""").fetchone()
    bbox = con.execute(f"""
        SELECT min(ST_X(geometry)), min(ST_Y(geometry)),
               max(ST_X(geometry)), max(ST_Y(geometry))
        FROM ({q}) WHERE geometry IS NOT NULL""").fetchone()
    tov = con.execute(f"""
        SELECT type_of_violence, count(*) FROM ({q})
        GROUP BY 1 ORDER BY 1""").fetchall()
    where_prec = con.execute(f"""
        SELECT where_prec, geo_precision, count(*) FROM ({q})
        GROUP BY 1, 2 ORDER BY 1""").fetchall()
    top_countries = con.execute(f"""
        SELECT country, iso3, count(*) AS n FROM ({q})
        GROUP BY 1, 2 ORDER BY n DESC, country LIMIT 10""").fetchall()
    code_status = con.execute(f"""
        SELECT code_status, count(*) FROM ({q})
        GROUP BY 1 ORDER BY 2 DESC""").fetchall()
    con.close()
    return {
        "n": row[0], "with_geom": row[1], "countries": row[2],
        "min_date": row[3], "max_date": row[4],
        "total_fatalities": row[5], "max_fatalities": row[6],
        "conflicts": row[7],
        "bbox": list(bbox), "type_of_violence": tov, "where_prec": where_prec,
        "top_countries": top_countries, "code_status": code_status,
    }

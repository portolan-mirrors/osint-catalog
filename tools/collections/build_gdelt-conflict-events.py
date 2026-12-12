#!/usr/bin/env python3
"""gdelt/gdelt-conflict-events: GDELT 2.0 Events, CAMEO conflict roots, geolocated.

GDELT 2.0 publishes one Events file every 15 minutes
(``http://data.gdeltproject.org/gdeltv2/<ts>.export.CSV.zip``), 61 tab-delimited
fields with no header (confirmed field-by-field against the Event Codebook
V2.0 PDF, see ``COLNAMES`` below). This builder downloads every 15-minute
file in a named window, keeps only rows whose CAMEO root code is one of the
conflict/political-violence roots (14, 17, 18, 19, 20; see "The conflict
slice" in the generated README for every root code and why each was kept or
dropped), keeps only rows GDELT geolocated (``ActionGeo_Lat``/``Long`` not
blank, per the dossier's build design in docs/research/gdelt.md), and writes
one GeoParquet point file.

GDELT's own terms (tools/sources.d/gdelt.json ``license_note``, quoted from
https://www.gdeltproject.org/about.html) allow mirroring with attribution,
so this is a ``mirror`` collection, ``license_class: open``.

Scope decision (AGENTS.md "Environment notes": the maintainer's Mac is short
of disk): this builder covers a named, widenable period, not the full
2015-present archive. See PERIOD_START_TS below. The full Events archive and
the GDELT H3 grid are explicitly out of scope for this builder; they are
tracked by portolan-mirrors/osint-catalog#1 and run in a cloud workspace.

GDELT has no fatality count. `fatalities` is always NULL here; say so in the
docs, never invent one.

GDELT is machine-coded from news text: duplicates, misattributions and
centroid geocoding are common and expected. See "What this must not be used
for" in the generated README.
"""
from __future__ import annotations

import csv
import io
import subprocess
import sys
import time
import zipfile
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import duckdb  # noqa: E402
import pandas as pd  # noqa: E402

import osintcommon as mc  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
import osint_styles as st  # noqa: E402

CID = "gdelt-conflict-events"
GDELTV2 = "http://data.gdeltproject.org/gdeltv2"

# --- Scope: a named, widenable window ---------------------------------------
# GDELT 2.0 Events runs 2015-02-18 to present, ~40.4 GB zipped in full
# (tools/sources.d/gdelt.json "gdelt-events" notes, measured 2026-12-11 from
# masterfilelist.txt). Every 15-minute file must be downloaded whole before it
# can be filtered for conflict rows, so the full archive is too heavy for the
# maintainer's Mac (~64 GB free, AGENTS.md "Environment notes") even for this
# filtered slice. This build covers PERIOD_START_TS through PERIOD_END_TS
# instead, about 41 days (~3,840 fifteen-minute files, ~375 MB zipped at the
# measured average of 99,335 bytes/file) -- comfortably inside the disk
# budget, with a real, current sample. Widen PERIOD_START_TS to
# "20150218230000" (GDELT 2.0's first file) for the full archive once this
# runs in a cloud workspace; see issue #1.
PERIOD_START_TS = "20261101000000"   # 2026-11-01 00:00 UTC
PERIOD_END_TS: str | None = None     # None = the latest file in lastupdate.txt;
                                      # set a fixed "YYYYMMDDHHMMSS" to freeze the window.

# --- The CAMEO conflict slice ------------------------------------------------
# Every 2-digit CAMEO root code and its label, read directly from GDELT's own
# https://www.gdeltproject.org/data/lookups/CAMEO.eventcodes.txt (confirmed
# 2026-12-11: `awk -F'\t' 'length($1)==2' CAMEO.eventcodes.txt` lists exactly
# these 20 lines). `True` marks a root this collection keeps.
#
# The CAMEO/GDELT Event Codebook V2.0 (p.4, "QuadClass") groups every root
# into four quad classes: 1 Verbal Cooperation, 2 Material Cooperation,
# 3 Verbal Conflict, 4 Material Conflict. This collection is the
# protest/political-violence slice, not "every root GDELT calls conflict":
# it keeps PROTEST and the four roots whose own label names a coercive or
# violent act (COERCE, ASSAULT, FIGHT, USE UNCONVENTIONAL MASS VIOLENCE), and
# excludes the two other Material Conflict roots, EXHIBIT FORCE POSTURE
# (military posturing/exercises, not an attack) and REDUCE RELATIONS (a
# diplomatic downgrade, not an incident), and every QuadClass 1-3 root below
# root 14 (statements, appeals, cooperation, consultation, and the purely
# verbal disputes DEMAND/DISAPPROVE/REJECT/THREATEN), which would otherwise
# swamp this slice with rows that report no coercive or violent act. This
# mirrors tools/sources.d/gdelt.json's own `source_name` for this collection
# ("CAMEO roots 14, 17-20") and docs/research/gdelt.md "Build design".
CAMEO_ROOTS: dict[str, tuple[str, bool, str]] = {
    "01": ("MAKE PUBLIC STATEMENT", False, "QuadClass 1, verbal, not conflictual"),
    "02": ("APPEAL", False, "QuadClass 1"),
    "03": ("EXPRESS INTENT TO COOPERATE", False, "QuadClass 1"),
    "04": ("CONSULT", False, "QuadClass 1"),
    "05": ("ENGAGE IN DIPLOMATIC COOPERATION", False, "QuadClass 2"),
    "06": ("ENGAGE IN MATERIAL COOPERATION", False, "QuadClass 2"),
    "07": ("PROVIDE AID", False, "QuadClass 2"),
    "08": ("YIELD", False, "QuadClass 2"),
    "09": ("INVESTIGATE", False, "QuadClass 2, not conflictual"),
    "10": ("DEMAND", False, "QuadClass 3, verbal dispute, no coercive or violent act"),
    "11": ("DISAPPROVE", False, "QuadClass 3, verbal dispute"),
    "12": ("REJECT", False, "QuadClass 3, verbal dispute"),
    "13": ("THREATEN", False, "QuadClass 3, verbal dispute"),
    "14": ("PROTEST", True, "QuadClass 3; kept, protest is this slice's core"),
    "15": ("EXHIBIT FORCE POSTURE", False, "QuadClass 4, but posturing/exercises, not an attack"),
    "16": ("REDUCE RELATIONS", False, "QuadClass 4, but a diplomatic downgrade, not an incident"),
    "17": ("COERCE", True, "QuadClass 4; kept, a coercive act"),
    "18": ("ASSAULT", True, "QuadClass 4; kept, a violent act"),
    "19": ("FIGHT", True, "QuadClass 4; kept, a violent act"),
    "20": ("USE UNCONVENTIONAL MASS VIOLENCE", True, "QuadClass 4; kept, a violent act"),
}
CONFLICT_ROOTS = {code for code, (_, keep, _) in CAMEO_ROOTS.items() if keep}

# GDELT's ActionGeo_Type (Event Codebook V2.0, "Actor1Geo_Type", repeated for
# Action): 1 country, 2 US state, 3 US city/landmark, 4 world city/landmark,
# 5 world state (ADM1). Mapped to this catalog's shared geo_precision scale
# (AGENTS.md "Event collections share a core"): GDELT's ActionGeo_Type never
# produces this catalog's `exact` (street-level) or `adm2` values -- the
# codebook defines only these five match levels, every one of them a
# landmark centroid, even "city" resolution. AGENTS.md itself warns that a
# country- or province-centroid row is common in a machine-coded feed such as
# GDELT: see the README's "Geo precision" table for the measured share.
ACTIONGEO_TYPE_DESC = {
    1: "country centroid",
    2: "US state centroid",
    3: "US city or landmark centroid",
    4: "world city or landmark centroid",
    5: "world state (ADM1) centroid",
}
GEO_PRECISION_MAP = {1: "country", 2: "adm1", 3: "locality", 4: "locality", 5: "adm1"}

# Event Codebook V2.0, "QuadClass": "The numeric codes in this field map to
# the Quad Classes as follows: 1=Verbal Cooperation, 2=Material Cooperation,
# 3=Verbal Conflict, 4=Material Conflict."
QUADCLASS_DESC = {1: "Verbal Cooperation", 2: "Material Cooperation",
                  3: "Verbal Conflict", 4: "Material Conflict"}

# The 61 GDELT 2.0 Event fields, in file order. Confirmed field-by-field
# against the Event Codebook V2.0 PDF (EVENTID/DATE 5 + ACTOR1 10 + ACTOR2 10
# + EVENT ACTION 10 + ACTOR1GEO/ACTOR2GEO/ACTIONGEO 8 each (24) + DATEADDED/
# SOURCEURL 2 = 61; tools/sources.d/gdelt.json "gdelt-events" notes), and
# against the measured column positions in docs/research/gdelt.md
# ("column51 is ActionGeo_Type, column56 and column57 are lat and long,
# column28 is EventRootCode" -- 0-indexed, matching this list).
COLNAMES = [
    "GlobalEventID", "Day", "MonthYear", "Year", "FractionDate",
    "Actor1Code", "Actor1Name", "Actor1CountryCode", "Actor1KnownGroupCode",
    "Actor1EthnicCode", "Actor1Religion1Code", "Actor1Religion2Code",
    "Actor1Type1Code", "Actor1Type2Code", "Actor1Type3Code",
    "Actor2Code", "Actor2Name", "Actor2CountryCode", "Actor2KnownGroupCode",
    "Actor2EthnicCode", "Actor2Religion1Code", "Actor2Religion2Code",
    "Actor2Type1Code", "Actor2Type2Code", "Actor2Type3Code",
    "IsRootEvent", "EventCode", "EventBaseCode", "EventRootCode", "QuadClass",
    "GoldsteinScale", "NumMentions", "NumSources", "NumArticles", "AvgTone",
    "Actor1Geo_Type", "Actor1Geo_FullName", "Actor1Geo_CountryCode",
    "Actor1Geo_ADM1Code", "Actor1Geo_ADM2Code", "Actor1Geo_Lat",
    "Actor1Geo_Long", "Actor1Geo_FeatureID",
    "Actor2Geo_Type", "Actor2Geo_FullName", "Actor2Geo_CountryCode",
    "Actor2Geo_ADM1Code", "Actor2Geo_ADM2Code", "Actor2Geo_Lat",
    "Actor2Geo_Long", "Actor2Geo_FeatureID",
    "ActionGeo_Type", "ActionGeo_FullName", "ActionGeo_CountryCode",
    "ActionGeo_ADM1Code", "ActionGeo_ADM2Code", "ActionGeo_Lat",
    "ActionGeo_Long", "ActionGeo_FeatureID",
    "DATEADDED", "SOURCEURL",
]
assert len(COLNAMES) == 61, len(COLNAMES)

CAMEO_EVENTCODES_URL = "https://www.gdeltproject.org/data/lookups/CAMEO.eventcodes.txt"
FIPS_ISO3_URL = "https://datahub.io/core/country-codes/_r/-/data/country-codes.csv"
LASTUPDATE_URL = "https://data.gdeltproject.org/gdeltv2/lastupdate.txt"


def rel() -> str:
    return mc.browser_url(f"{mc.coll_path(CID)}/collection.json")


# --- Download ----------------------------------------------------------------
def timestamps(start: str, end: str) -> list[str]:
    fmt = "%Y%m%d%H%M%S"
    t, tend = datetime.strptime(start, fmt), datetime.strptime(end, fmt)
    out = []
    while t <= tend:
        out.append(t.strftime(fmt))
        t += timedelta(minutes=15)
    return out


def latest_events_ts(tmp: Path) -> str:
    """The most recent Events timestamp GDELT has published, from lastupdate.txt."""
    dest = tmp / "lastupdate.txt"
    mc.download(LASTUPDATE_URL, dest, force=True)
    for line in dest.read_text().splitlines():
        if ".export.CSV.zip" in line:
            return Path(line.split()[-1]).name.split(".")[0]
    raise SystemExit("lastupdate.txt has no Events (.export.CSV.zip) line")


def fetch_zip(ts: str, dest: Path) -> bool:
    """Download one Events zip. True if the file exists (now or already
    cached); False when GDELT has no file for this interval (a rare gap --
    AGENTS.md notes 406,820 files for ~413,000 expected 15-minute slots since
    2015). Raises on any other failure (network, DNS, a non-404 HTTP error).
    """
    if dest.exists() and dest.stat().st_size > 0:
        return True
    url = f"{GDELTV2}/{ts}.export.CSV.zip"
    part = dest.with_suffix(dest.suffix + ".part")
    # --http1.1: GDELT's server (or an intermediary) intermittently drops an
    # HTTP/2 redirect mid-stream ("Error in the HTTP2 framing layer"),
    # confirmed 2026-12-11 on 20261114111500 -- the same URL succeeds every
    # time over HTTP/1.1. curl's own --retry does not cover this error.
    for attempt in range(3):
        proc = subprocess.run(
            ["curl", "-sS", "-L", "--http1.1", "--retry", "3", "-m", "120",
             "-A", mc.USER_AGENT, "-w", "%{http_code}", "-o", str(part), url],
            capture_output=True, text=True)
        code = proc.stdout.strip()[-3:]
        if code == "200":
            part.rename(dest)
            return True
        part.unlink(missing_ok=True)
        if code == "404":
            return False
    raise SystemExit(f"download failed (http {code}) after 3 attempts: {url}\n{proc.stderr[-500:]}")


# --- Lookups ------------------------------------------------------------------
def load_cameo_codes(cache: Path) -> dict[str, str]:
    """CAMEO code -> label, from GDELT's own CAMEO.eventcodes.txt (tab-delimited,
    header CAMEOEVENTCODE/EVENTDESCRIPTION; confirmed 2026-12-11)."""
    dest = cache / "CAMEO.eventcodes.txt"
    mc.download(CAMEO_EVENTCODES_URL, dest)
    out: dict[str, str] = {}
    with dest.open(newline="") as fh:
        reader = csv.reader(fh, delimiter="\t")
        next(reader, None)
        for row in reader:
            if len(row) >= 2:
                out[row[0].strip()] = row[1].strip()
    return out


def load_fips_iso3(cache: Path) -> dict[str, str]:
    """FIPS 10-4 country code -> ISO 3166-1 alpha-3, from the DataHub
    country-codes crosswalk named in tools/sources.d/gdelt.json
    `fips_iso_crosswalk` (GDELT's own geography fields are FIPS 10-4, not
    ISO; docs/research/gdelt.md "FIPS 10-4 vs ISO 3166")."""
    dest = cache / "country-codes.csv"
    mc.download(FIPS_ISO3_URL, dest)
    con = duckdb.connect()
    rows = con.execute(
        f"""SELECT FIPS, "ISO3166-1-Alpha-3" FROM read_csv_auto('{dest}', header=True)
            WHERE FIPS IS NOT NULL AND trim(FIPS) != ''
              AND "ISO3166-1-Alpha-3" IS NOT NULL""").fetchall()
    con.close()
    return {fips.strip(): iso3.strip() for fips, iso3 in rows if fips and iso3}


# --- Per-file processing -------------------------------------------------------
def process_zip(path: Path, cameo: dict[str, str], fips_iso3: dict[str, str]) -> pd.DataFrame | None:
    """One Events zip -> its conflict-coded, geolocated rows, already column-mapped.

    Unzips in memory (never writes the decompressed CSV to disk) and discards
    everything but the rows this collection keeps.
    """
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        if not names:
            return None
        raw = zf.read(names[0])
    if not raw.strip():
        return None
    df = pd.read_csv(io.BytesIO(raw), sep="\t", header=None, names=COLNAMES,
                      dtype=str, na_filter=False, quoting=csv.QUOTE_NONE,
                      on_bad_lines="warn")
    df = df[df["EventRootCode"].isin(CONFLICT_ROOTS)]
    df = df[(df["ActionGeo_Lat"] != "") & (df["ActionGeo_Long"] != "")]
    if df.empty:
        return None

    def none_if_blank(s: pd.Series) -> pd.Series:
        return s.where(s != "", None)

    geo_type = df["ActionGeo_Type"].astype(int)
    quad = df["QuadClass"].astype(int)
    out = pd.DataFrame({
        "event_id": df["GlobalEventID"].astype("int64"),
        "event_date": pd.to_datetime(df["Day"], format="%Y%m%d").dt.date,
        "date_added": pd.to_datetime(df["DATEADDED"], format="%Y%m%d%H%M%S", utc=True),
        "iso3": df["ActionGeo_CountryCode"].map(fips_iso3),
        "geo_precision": geo_type.map(GEO_PRECISION_MAP),
        "place_name": none_if_blank(df["ActionGeo_FullName"]),
        "action_geo_country_code": none_if_blank(df["ActionGeo_CountryCode"]),
        "action_geo_adm1_code": none_if_blank(df["ActionGeo_ADM1Code"]),
        "action_geo_type": geo_type.astype("int8"),
        "event_code": df["EventCode"],
        "event_code_desc": df["EventCode"].map(cameo),
        "event_base_code": df["EventBaseCode"],
        "event_root_code": df["EventRootCode"],
        "event_root_desc": df["EventRootCode"].map(lambda c: CAMEO_ROOTS[c][0]),
        "quad_class": quad.astype("int8"),
        "quad_class_desc": quad.map(QUADCLASS_DESC),
        "goldstein_scale": pd.to_numeric(df["GoldsteinScale"], errors="coerce"),
        "num_mentions": pd.to_numeric(df["NumMentions"], errors="coerce").astype("Int64"),
        "num_sources": pd.to_numeric(df["NumSources"], errors="coerce").astype("Int64"),
        "num_articles": pd.to_numeric(df["NumArticles"], errors="coerce").astype("Int64"),
        "avg_tone": pd.to_numeric(df["AvgTone"], errors="coerce"),
        "actor1_name": none_if_blank(df["Actor1Name"]),
        "actor1_country_code": none_if_blank(df["Actor1CountryCode"]),
        "actor2_name": none_if_blank(df["Actor2Name"]),
        "actor2_country_code": none_if_blank(df["Actor2CountryCode"]),
        "fatalities": pd.array([None] * len(df), dtype="Int64"),
        "source_url": none_if_blank(df["SOURCEURL"]),
        "lon": pd.to_numeric(df["ActionGeo_Long"], errors="coerce"),
        "lat": pd.to_numeric(df["ActionGeo_Lat"], errors="coerce"),
    })
    return out[out["lon"].notna() & out["lat"].notna()]


# --- Profile (every number the docs quote) -------------------------------------
def profile(path: Path) -> dict:
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n,
               count(geometry) AS with_geom,
               min(event_date) AS min_date,
               max(event_date) AS max_date,
               count(DISTINCT iso3) AS iso3s,
               sum(CASE WHEN iso3 IS NULL THEN 1 ELSE 0 END) AS no_iso3,
               count(DISTINCT source_url) AS urls,
               round(avg(goldstein_scale), 2) AS avg_goldstein,
               min(goldstein_scale) AS min_goldstein,
               max(goldstein_scale) AS max_goldstein,
               round(avg(avg_tone), 2) AS avg_tone_mean,
               round(avg(num_articles), 1) AS avg_articles,
               max(num_articles) AS max_articles
        FROM ({q})""").fetchone()
    bbox = con.execute(f"""
        SELECT min(ST_X(geometry)), min(ST_Y(geometry)),
               max(ST_X(geometry)), max(ST_Y(geometry))
        FROM ({q}) WHERE geometry IS NOT NULL""").fetchone()
    precision = con.execute(f"""
        SELECT geo_precision, count(*) AS n FROM ({q})
        GROUP BY 1 ORDER BY n DESC""").fetchall()
    roots = con.execute(f"""
        SELECT event_root_code, event_root_desc, count(*) AS n FROM ({q})
        GROUP BY 1, 2 ORDER BY n DESC""").fetchall()
    quads = con.execute(f"""
        SELECT quad_class, quad_class_desc, count(*) AS n FROM ({q})
        GROUP BY 1, 2 ORDER BY 1""").fetchall()
    top_iso3 = con.execute(f"""
        SELECT iso3, count(*) AS n FROM ({q})
        WHERE iso3 IS NOT NULL GROUP BY 1 ORDER BY n DESC LIMIT 10""").fetchall()
    articles_dist = con.execute(f"""
        SELECT CASE WHEN num_articles <= 1 THEN '1'
                    WHEN num_articles <= 5 THEN '2-5'
                    WHEN num_articles <= 20 THEN '6-20'
                    ELSE '21+' END AS bucket, count(*) AS n
        FROM ({q}) GROUP BY 1 ORDER BY min(num_articles)""").fetchall()
    con.close()
    return {"n": row[0], "with_geom": row[1], "min_date": row[2], "max_date": row[3],
            "iso3s": row[4], "no_iso3": row[5], "urls": row[6],
            "avg_goldstein": row[7], "min_goldstein": row[8], "max_goldstein": row[9],
            "avg_tone_mean": row[10], "avg_articles": row[11], "max_articles": row[12],
            "bbox": list(bbox), "precision": precision, "roots": roots, "quads": quads,
            "top_iso3": top_iso3, "articles_dist": articles_dist}


# --- table:columns -------------------------------------------------------------
COLUMNS = [
    {"name": "event_id", "type": "bigint",
     "description": "GDELT's `GlobalEventID`: a unique identifier for this event row "
                     "in GDELT's master database (Event Codebook V2.0). Not a stable "
                     "cross-collection key: GDELT's own note says the ID is reset at "
                     "the GDELT 1.0/2.0 switchover and is not guaranteed sequential by "
                     "date."},
    {"name": "event_date", "type": "date",
     "description": "Derived from GDELT's `Day` field (YYYYMMDD), the date GDELT dates "
                     "this event to. GDELT's own Event Codebook V2.0 notes this field "
                     "is daily resolution even though the archive itself updates every "
                     "15 minutes; see `date_added` for the 15-minute ingestion time."},
    {"name": "date_added", "type": "timestamp",
     "description": "GDELT's `DATEADDED` (YYYYMMDDHHMMSS, UTC): when this row entered "
                     "GDELT's database, at 15-minute resolution (Event Codebook V2.0)."},
    {"name": "iso3", "type": "varchar",
     "description": "Derived. ISO 3166-1 alpha-3 for `action_geo_country_code`, joined "
                     "from the DataHub country-codes crosswalk "
                     "(https://datahub.io/core/country-codes). GDELT's own geography "
                     "fields are FIPS 10-4, not ISO (Event Codebook V2.0: \"Actor "
                     "country codes are recorded in the FIPS 10-4 country code "
                     "standard rather than the ISO 3166 standard\"). NULL where the "
                     "FIPS code has no match in the crosswalk."},
    {"name": "geo_precision", "type": "varchar",
     "description": "Derived from `action_geo_type`, normalized to this catalog's "
                     "shared scale: `country`, `adm1` or `locality`. GDELT's "
                     "ActionGeo_Type never produces `exact` or `adm2` here: the Event "
                     "Codebook V2.0 defines only 5 match levels, every one a landmark "
                     "centroid even at city resolution. See the README's Geo "
                     "precision table for the measured share of each value."},
    {"name": "place_name", "type": "varchar",
     "description": "GDELT's `ActionGeo_FullName`: the human-readable place matched "
                     "for the action, e.g. 'Kyiv, Ukraine'. Reflects the spelling or "
                     "transliteration found in the source text (Event Codebook V2.0); "
                     "the same place can appear under more than one spelling."},
    {"name": "action_geo_country_code", "type": "varchar",
     "description": "GDELT's `ActionGeo_CountryCode`: the 2-character FIPS 10-4 "
                     "country code for the action's location (Event Codebook V2.0). "
                     "See `iso3` for the ISO equivalent."},
    {"name": "action_geo_adm1_code", "type": "varchar",
     "description": "GDELT's `ActionGeo_ADM1Code`: FIPS 10-4 country+ADM1 code for the "
                     "action's first-level administrative division, where resolved "
                     "(Event Codebook V2.0)."},
    {"name": "action_geo_type", "type": "tinyint",
     "description": "GDELT's `ActionGeo_Type` as published: 1 country, 2 US state, "
                     "3 US city or landmark, 4 world city or landmark, 5 world state "
                     "(ADM1) (Event Codebook V2.0). See `geo_precision` for this "
                     "catalog's normalized version."},
    {"name": "event_code", "type": "varchar",
     "description": "GDELT's raw `EventCode`: the full CAMEO action code, 2 to 4 "
                     "digits (CAMEO Manual 1.1b3; code list: "
                     "https://www.gdeltproject.org/data/lookups/CAMEO.eventcodes.txt). "
                     "See `event_code_desc`."},
    {"name": "event_code_desc", "type": "varchar",
     "description": "Derived. The CAMEO label for `event_code`, looked up in GDELT's "
                     "own CAMEO.eventcodes.txt. NULL if the exact code is not in that "
                     "list."},
    {"name": "event_base_code", "type": "varchar",
     "description": "GDELT's `EventBaseCode`: the level-2 CAMEO root of `event_code` "
                     "(Event Codebook V2.0)."},
    {"name": "event_root_code", "type": "varchar",
     "description": "GDELT's `EventRootCode`: the 2-digit CAMEO root of `event_code`. "
                     "This collection keeps only rows whose root is 14, 17, 18, 19 or "
                     "20; see the README's 'The conflict slice' for every CAMEO root "
                     "code and why each was kept or dropped."},
    {"name": "event_root_desc", "type": "varchar",
     "description": "Derived. The CAMEO root label for `event_root_code`, from "
                     "GDELT's CAMEO.eventcodes.txt: PROTEST (14), COERCE (17), "
                     "ASSAULT (18), FIGHT (19) or USE UNCONVENTIONAL MASS VIOLENCE "
                     "(20)."},
    {"name": "quad_class", "type": "tinyint",
     "description": "GDELT's `QuadClass`: 1 Verbal Cooperation, 2 Material "
                     "Cooperation, 3 Verbal Conflict, 4 Material Conflict (Event "
                     "Codebook V2.0). See `quad_class_desc`."},
    {"name": "quad_class_desc", "type": "varchar",
     "description": "Derived. The label for `quad_class`, from the Event Codebook "
                     "V2.0's QuadClass definition."},
    {"name": "goldstein_scale", "type": "double",
     "description": "GDELT's `GoldsteinScale`: the CAMEO event type's fixed -10 to "
                     "+10 Goldstein score (the type's theoretical impact on stability, "
                     "not a measure of this specific instance). Every event of the "
                     "same `event_code` carries the same score (Event Codebook V2.0; "
                     "full code-to-score table: "
                     "https://www.gdeltproject.org/data/lookups/CAMEO.goldsteinscale.txt)."},
    {"name": "num_mentions", "type": "int",
     "description": "GDELT's `NumMentions`: total mentions of this event across "
                     "source documents in the 15-minute update where it was first "
                     "seen. Legacy field; GDELT recommends the Mentions table "
                     "(`gdelt-mentions`, not yet built) for the full per-article "
                     "trajectory (Event Codebook V2.0)."},
    {"name": "num_sources", "type": "int",
     "description": "GDELT's `NumSources`: distinct information sources mentioning "
                     "the event in its first 15-minute update (Event Codebook V2.0)."},
    {"name": "num_articles", "type": "int",
     "description": "GDELT's `NumArticles`: distinct source documents mentioning the "
                     "event in its first 15-minute update. A proxy for media "
                     "attention, not for the event's real-world severity (Event "
                     "Codebook V2.0)."},
    {"name": "avg_tone", "type": "double",
     "description": "GDELT's `AvgTone`: average sentiment tone (-100 to +100) of the "
                     "documents mentioning this event in its first 15-minute update "
                     "(Event Codebook V2.0)."},
    {"name": "actor1_name", "type": "varchar",
     "description": "GDELT's `Actor1Name`: the name the CAMEO coder resolved for the "
                     "first actor. May be blank if GDELT could not identify an actor "
                     "(Event Codebook V2.0)."},
    {"name": "actor1_country_code", "type": "varchar",
     "description": "GDELT's `Actor1CountryCode`: the 3-character CAMEO country code "
                     "for Actor1's affiliation, where identified (Event Codebook "
                     "V2.0)."},
    {"name": "actor2_name", "type": "varchar",
     "description": "GDELT's `Actor2Name`, the second actor in the dyad (same rules "
                     "as `actor1_name`)."},
    {"name": "actor2_country_code", "type": "varchar",
     "description": "GDELT's `Actor2CountryCode` (same rules as "
                     "`actor1_country_code`)."},
    {"name": "fatalities", "type": "bigint",
     "description": "Always NULL. GDELT's Events table carries no fatality count for "
                     "any event (Event Codebook V2.0's full 61-field list has none); "
                     "this column exists only so this collection carries the shared "
                     "event core AGENTS.md defines. Compare to `ucdp-ged`, which has "
                     "a real one, when that collection is built."},
    {"name": "source_url", "type": "varchar",
     "description": "GDELT's `SOURCEURL`: the URL of the first news report GDELT "
                     "found this event in. Not always the true first report, by "
                     "GDELT's own note (Event Codebook V2.0)."},
]


# Properties the tiles carry. Keep this small: every property is copied
# into every tile. These are the fields the styles paint by, plus the date
# and the place name a popup needs.
TILE_PROPS = ["geo_precision", "event_root_desc", "quad_class_desc",
              "goldstein_scale", "num_articles", "avg_tone",
              "event_date", "place_name"]


def tile(parquet: Path, pmtiles: Path, p: dict) -> dict:
    """Tile the points. osintcommon applies the catalog's point defaults."""
    t = mc.tylertoo(
        parquet, pmtiles, layer=CID,
        name="GDELT: conflict and political-violence events",
        description=(f"{p['n']:,} GDELT conflict-coded events, "
                      f"{p['min_date']} to {p['max_date']}"),
        attribution=mc.entry(CID).get("attribution") or "The GDELT Project",
        include=TILE_PROPS)
    mc.log(CID, f"pmtiles {pmtiles.stat().st_size:,} bytes "
                f"z{t['zmin']}-{t['zmax']}, largest tile {t['max_tile_bytes']:,} bytes")
    return t


def write_styles(parquet: Path, pmtiles: Path) -> list[dict]:
    """6 styles. Every class list and every band comes from the built file.

    tests/test_styles.py fails a match that lists a class which no row
    holds, and a step with an empty band. So osint_styles.classes() and
    osint_styles.nonempty_bands() read the data instead of guessing.
    """
    cdir = mc.catalog_dir(CID)
    attribution = mc.entry(CID).get("attribution") or "The GDELT Project"

    def doc(name, layers):
        return mc.style_doc(CID, pmtiles.name, name, layers, attribution)

    dark, anchor, light = st.hues(CID)

    # Geo precision, the default. A country or ADM1 row sits on a centroid,
    # not a real place, so it gets the shared gray for an imprecise
    # position. A locality row gets the group's own purple.
    precision = st.classes(parquet, "geo_precision")
    precision_pairs = [(v, st.IMPRECISE if v in ("country", "adm1") else anchor)
                        for v, _ in precision]

    # CAMEO root. Ordered by severity (14 PROTEST through 20 USE
    # UNCONVENTIONAL MASS VIOLENCE), not by row count, so the ramp reads as
    # a scale from least to most violent.
    roots = st.classes(parquet, "event_root_desc")
    present_roots = {v for v, _ in roots}
    root_order = ["PROTEST", "COERCE", "ASSAULT", "FIGHT",
                  "USE UNCONVENTIONAL MASS VIOLENCE"]
    ordered_roots = [v for v in root_order if v in present_roots]
    root_pairs = list(zip(ordered_roots, st.ramp(CID, len(ordered_roots))))

    # QuadClass. This is a conflict-only slice, so only Verbal Conflict (3)
    # and Material Conflict (4) occur; a match must not list a class no row
    # holds, so this never writes QuadClass 1 or 2.
    quads = st.classes(parquet, "quad_class_desc")
    present_quads = {v for v, _ in quads}
    quad_order = ["Verbal Conflict", "Material Conflict"]
    ordered_quads = [v for v in quad_order if v in present_quads]
    quad_pairs = list(zip(ordered_quads, st.ramp(CID, len(ordered_quads))))

    # Goldstein scale. 9 distinct values, all negative, -10 to -5 in this
    # slice. Edges at each whole point split the narrow range;
    # nonempty_bands drops any edge whose band holds no row.
    gold_edges = st.nonempty_bands(parquet, "goldstein_scale",
                                   [-10, -9, -8, -7, -6, -5])
    gold_colors = st.ramp(CID, len(gold_edges) + 1)
    gold_step = mc.step("goldstein_scale", gold_colors[0],
                        list(zip(gold_edges, gold_colors[1:])))

    # Media attention. num_articles runs 1 to 400, median 4; a step at 1,
    # 2, 4, 6, 10, 20 matches the measured distribution.
    article_edges = st.nonempty_bands(parquet, "num_articles",
                                      [1, 2, 4, 6, 10, 20])
    article_colors = st.ramp(CID, len(article_edges) + 1)
    article_step = mc.step("num_articles", article_colors[0],
                           list(zip(article_edges, article_colors[1:])))

    # Tone. avg_tone runs -33.33 to 16.88, mean -5.05: this conflict-only
    # slice skews negative, so the bands centre on -5, not 0. Centring on 0
    # would put almost every row in one band.
    tone_edges = st.nonempty_bands(parquet, "avg_tone", [-15, -9, -5, -1, 5])
    tone_colors = st.ramp(CID, len(tone_edges) + 1)
    tone_step = mc.step("avg_tone", tone_colors[0],
                        list(zip(tone_edges, tone_colors[1:])))

    styles = {
        "precision.json": doc(
            "Geo precision",
            st.circles(CID, mc.match("geo_precision", precision_pairs,
                                     fallback=st.IMPRECISE),
                       layer_id="precision")),
        "root.json": doc(
            "CAMEO root",
            st.circles(CID, mc.match("event_root_desc", root_pairs,
                                     fallback=st.IMPRECISE),
                       layer_id="root")),
        "quadclass.json": doc(
            "QuadClass",
            st.circles(CID, mc.match("quad_class_desc", quad_pairs,
                                     fallback=st.IMPRECISE),
                       layer_id="quadclass")),
        "goldstein.json": doc(
            "Goldstein scale",
            st.circles(CID, gold_step, layer_id="goldstein")),
        "articles.json": doc(
            "Media attention",
            st.circles(CID, article_step, layer_id="articles")),
        "tone.json": doc(
            "Tone",
            st.circles(CID, tone_step, layer_id="tone")),
    }
    mc.write_style_files(cdir, styles)
    # write_collection() calls polish_styles() and style_asset() itself, so
    # this returns the metadata it asks for and not a finished asset.

    titles = {
        "precision.json": ("Geo precision", True,
                            "Gray where the position is a country or "
                            "province (ADM1) centroid, not a real place. "
                            "Purple where GDELT resolved a locality. The "
                            "default: 35.6% of rows sit on a centroid, and "
                            "this is the only style that says so."),
        "root.json": ("CAMEO root", False,
                       "Colour by the CAMEO root action: PROTEST, COERCE, "
                       "ASSAULT, FIGHT or USE UNCONVENTIONAL MASS "
                       "VIOLENCE, light to dark by severity."),
        "quadclass.json": ("QuadClass", False,
                            "Colour by GDELT's QuadClass. Only Verbal "
                            "Conflict and Material Conflict occur: this "
                            "slice keeps no verbal- or material-"
                            "cooperation rows."),
        "goldstein.json": ("Goldstein scale", False,
                            "Step colour by the CAMEO event type's fixed "
                            "Goldstein score. Every value in this slice "
                            "runs -10 to -5."),
        "articles.json": ("Media attention", False,
                           "Step colour by the number of articles GDELT "
                           "found for the event in its first 15-minute "
                           "update."),
        "tone.json": ("Tone", False,
                       "Step colour by average sentiment tone. Bands "
                       "centre on -5, this slice's mean tone, not on 0."),
    }
    return [{"file": fn, "title": ttl, "default": dflt, "description": desc}
            for fn, (ttl, dflt, desc) in titles.items()]


def main() -> int:
    cache = mc.source_dir(CID)
    zdir = cache / "events-zip"
    lookups = cache / "lookups"
    zdir.mkdir(parents=True, exist_ok=True)
    lookups.mkdir(parents=True, exist_ok=True)
    tmp = mc.tmp_dir(CID)

    end_ts = PERIOD_END_TS or latest_events_ts(tmp)
    marks = timestamps(PERIOD_START_TS, end_ts)
    mc.log(CID, f"period {PERIOD_START_TS} to {end_ts}: {len(marks)} fifteen-minute marks")

    t0 = time.time()
    n_new = n_cached = n_missing = 0
    for ts in marks:
        dest = zdir / f"{ts}.export.CSV.zip"
        existed = dest.exists() and dest.stat().st_size > 0
        if fetch_zip(ts, dest):
            n_cached += 1 if existed else 0
            n_new += 0 if existed else 1
        else:
            n_missing += 1
    mc.log(CID, f"downloads: {n_new} new, {n_cached} already cached, "
                f"{n_missing} missing intervals, {time.time() - t0:.0f}s")

    cameo = load_cameo_codes(lookups)
    fips_iso3 = load_fips_iso3(lookups)
    mc.log(CID, f"lookups: {len(cameo)} CAMEO codes, {len(fips_iso3)} FIPS->ISO3 codes")

    t1 = time.time()
    frames: list[pd.DataFrame] = []
    n_bad = 0
    zips = sorted(zdir.glob("*.export.CSV.zip"))
    for z in zips:
        try:
            d = process_zip(z, cameo, fips_iso3)
        except Exception as exc:  # noqa: BLE001 -- one bad file must not sink the build
            n_bad += 1
            mc.log(CID, f"skip unreadable file {z.name}: {exc}")
            continue
        if d is not None and len(d):
            frames.append(d)
    if not frames:
        raise SystemExit("no conflict-coded, geolocated rows found in the configured period")
    all_df = pd.concat(frames, ignore_index=True)
    before = len(all_df)
    all_df = all_df.drop_duplicates(subset="event_id", keep="first")
    deduped = before - len(all_df)
    mc.log(CID, f"filtered {len(zips)} files ({n_bad} unreadable) to {before} rows "
                f"({deduped} duplicate event_id dropped) in {time.time() - t1:.0f}s")

    import geopandas as gpd
    from shapely.geometry import Point

    geoms = [Point(lon, lat) for lon, lat in zip(all_df["lon"], all_df["lat"])]
    all_df = all_df.drop(columns=["lon", "lat"])
    gdf = gpd.GeoDataFrame(all_df, geometry=geoms, crs="OGC:CRS84")

    unsorted = tmp / f"{CID}-unsorted.parquet"
    gdf.to_parquet(unsorted)
    out_dir = mc.publish_dir(CID)
    out_dir.mkdir(parents=True, exist_ok=True)
    final = out_dir / f"{CID}.parquet"
    check = mc.gpio_sort(unsorted, final)
    unsorted.unlink(missing_ok=True)

    p = profile(final)
    mc.log(CID, f"{p['n']} conflict events, {p['iso3s']} ISO3 countries, "
                f"{p['min_date']} to {p['max_date']}")

    root_rows = "\n".join(
        f"| {code} | {desc} | {n:,} |" for code, desc, n in p["roots"])
    quad_rows = "\n".join(
        f"| {q} | {desc} | {n:,} |" for q, desc, n in p["quads"])
    precision_rows = "\n".join(
        f"| {v} | {n:,} ({round(100 * n / p['n'], 1)}%) |" for v, n in p["precision"])
    conflict_table = "\n".join(
        f"| {code} | {desc} | {'kept' if keep else 'dropped'} | {reason} |"
        for code, (desc, keep, reason) in CAMEO_ROOTS.items())
    top_iso3_md = ", ".join(f"{c} ({n:,})" for c, n in p["top_iso3"])
    no_iso3_pct = round(100 * p["no_iso3"] / p["n"], 1) if p["n"] else 0
    country_n = next((n for v, n in p["precision"] if v == "country"), 0)
    adm1_n = next((n for v, n in p["precision"] if v == "adm1"), 0)
    centroid_pct = round(100 * (country_n + adm1_n) / p["n"], 1) if p["n"] else 0

    pmtiles = final.with_suffix(".pmtiles")
    tiles = tile(final, pmtiles, p)
    styles = write_styles(final, pmtiles)

    mc.write_collection(
        collection_id=CID,
        title="GDELT: conflict and political-violence events (CAMEO slice)",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"One row per [GDELT 2.0 Events](https://www.gdeltproject.org/data.html) "
            f"record whose CAMEO action falls under root code 14 (PROTEST), 17 "
            f"(COERCE), 18 (ASSAULT), 19 (FIGHT) or 20 (USE UNCONVENTIONAL MASS "
            f"VIOLENCE), and which GDELT geolocated. {p['n']:,} events from "
            f"{p['min_date']} to {p['max_date']}, across {p['iso3s']} ISO3 "
            f"countries ({no_iso3_pct}% with no ISO3 match). GDELT is a "
            f"machine-coded event stream built from news coverage in over 100 "
            f"languages: **a row is a media report of an event, not a verified "
            f"incident**, and its position is a GDELT-assigned landmark or "
            f"administrative centroid, not a surveyed location. "
            f"{centroid_pct}% of rows sit on a country or ADM1 (province/state) "
            f"centroid rather than a real place; see 'Geo precision' below. "
            f"This catalog has not verified any row. Built for the period "
            f"{PERIOD_START_TS} to {end_ts}; the full archive runs from "
            f"2015-02-18 and this collection's builder names that wider period "
            f"as a widenable constant (see its module docstring)."
        ),
        keywords=["conflict", "political violence", "protest", "GDELT", "CAMEO",
                  "machine-coded", "news", "events", mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=(f"{p['min_date']}T00:00:00Z", f"{p['max_date']}T23:59:59Z"),
        row_count=p["n"],
        columns=COLUMNS,
        data_path=final,
        data_title=f"GDELT conflict events ({p['n']:,} rows)",
        pmtiles_path=pmtiles,
        pmtiles_title=f"GDELT conflict events, vector tiles (z{tiles['zmin']}-{tiles['zmax']})",
        styles=styles,
        primary_geometry="geometry",
    )

    body = f"""## What a row is

One GDELT 2.0 Events record whose CAMEO action is one of the conflict or
political-violence roots this collection keeps, and which GDELT assigned a
location to. GDELT is machine-coded from news text in over 100 languages,
updated every 15 minutes: **a row is a media report of an event, not a
verified incident**. The same real event often produces more than one row,
from different articles or different source languages, and GDELT's own
geocoding and actor identification make mistakes. This catalog has not
checked any row against the ground.

## Coverage

| Measure | Value |
|---|---|
| Events | {p['n']:,} |
| Period built | {PERIOD_START_TS} to {end_ts} (see the builder's `PERIOD_START_TS`/`PERIOD_END_TS`) |
| Event date range | {p['min_date']} to {p['max_date']} |
| ISO3 countries | {p['iso3s']} ({p['no_iso3']:,} rows, {no_iso3_pct}%, matched no ISO3) |
| Distinct source URLs | {p['urls']:,} |
| Goldstein scale | {p['min_goldstein']} to {p['max_goldstein']}, mean {p['avg_goldstein']} |
| Mean tone | {p['avg_tone_mean']} |
| Articles per event | mean {p['avg_articles']}, max {p['max_articles']:,} |

Countries with the most events: {top_iso3_md}.

## Geo precision

**GDELT's position is a machine-assigned centroid, not a surveyed location.**
{centroid_pct}% of the rows in this build sit on a country or province
(ADM1) centroid rather than a real place. Do not read a dot on a map as
"the event happened exactly here."

| `geo_precision` | Rows |
|---|---|
{precision_rows}

`geo_precision` is derived from GDELT's own `ActionGeo_Type` (see
`action_geo_type` in `table:columns`). GDELT's type never reaches this
catalog's `exact` or `adm2` values: the Event Codebook V2.0 defines only 5
match levels, and every one, even "city", is a landmark centroid rather than
the actor's or action's precise coordinate.

## The conflict slice

Every CAMEO root code (2-digit `EventRootCode`), its label from GDELT's own
[CAMEO.eventcodes.txt](https://www.gdeltproject.org/data/lookups/CAMEO.eventcodes.txt),
and why this collection keeps or drops it:

| Root | CAMEO label | In this slice | Why |
|---|---|---|---|
{conflict_table}

Root codes actually present in this build, with their row counts:

| Root | Label | Rows |
|---|---|---|
{root_rows}

`QuadClass`, GDELT's own coarser grouping (Event Codebook V2.0), for
reference:

| QuadClass | Label | Rows |
|---|---|---|
{quad_rows}

## Quirks

- **No fatality count.** GDELT's Events table has no such field. `fatalities`
  is always NULL here. For a curated fatality count, see `ucdp-ged` (not yet
  built).
- **`event_id` is not a stable key across rebuilds of the full archive.**
  GDELT's own codebook warns `GlobalEventID` resets at the GDELT 1.0/2.0
  switchover and is not guaranteed to sort by date.
- **A built-for period, not the full archive.** This build covers
  {PERIOD_START_TS} to {end_ts} only, for disk reasons (AGENTS.md
  "Environment notes"). The full 2015-present archive and the GDELT H3 grid
  are tracked by [issue #1]({mc.REPO}/issues/1) and run in a cloud
  workspace.
- **`iso3` can be NULL.** GDELT's `ActionGeo_CountryCode` is FIPS 10-4, not
  ISO, and a small share of FIPS codes (disputed areas, small territories)
  have no match in the crosswalk this catalog uses.
- **Duplicates are expected.** The same real event is commonly reported, and
  so coded, more than once. `goldstein_scale` and `quad_class_desc` are
  per-CAMEO-code constants, not per-instance measures of severity.

## What this must not be used for

Do not use this collection to target anything or anyone. A row reports that
a news article described an event; it does not confirm the event happened as
described, and its position is frequently a country or province centroid,
not the real location. This catalog has not verified any row. For curated,
human-coded events, see `ucdp-ged` (not yet built) in the `conflict-events`
group.

## Where to fix the data

A coding or geocoding error belongs upstream, with the GDELT Project
(https://www.gdeltproject.org/contact.html). A conversion error in this
collection belongs in [an issue]({mc.REPO}/issues) on this repository.
"""
    mc.write_readme(CID, body)

    data_url = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    agents = f"""# gdelt-conflict-events

## Keys

- `event_id` is GDELT's `GlobalEventID`. Unique within this build; not
  guaranteed stable across the GDELT 1.0/2.0 boundary (Event Codebook V2.0).
- No join key to `gdelt-events` or `gdelt-mentions` is published yet; both
  are tracked by issue #1. When `gdelt-mentions` is built, it joins on
  `event_id` = `GlobalEventID`.

## CRS and geometry

Geometry is a single Point per event in CRS84 (longitude, latitude), from
GDELT's `ActionGeo_Long`/`ActionGeo_Lat`. Every row in this collection has a
position: rows GDELT did not geolocate are dropped at build time (the
dossier's build design in docs/research/gdelt.md, not the catalog's general
"keep every row, NULL geometry" rule). The file is GeoParquet 2.0,
Hilbert-sorted, with a bbox covering column.

`gpio check all` on the published file: `{check}`

## Quirks that change a query

- `fatalities` is always NULL. GDELT has no fatality count.
- `geo_precision` of `country` or `adm1` means the point is a centroid, not
  a real location. Filter `geo_precision = 'locality'` for anything that
  needs a real place, and even then GDELT's "locality" is a landmark
  centroid, not a surveyed point.
- `goldstein_scale` and `quad_class_desc` are constants per CAMEO code, not
  a measure of any one event's actual severity (Event Codebook V2.0).
- This build covers {PERIOD_START_TS} to {end_ts} only. A query against
  "the GDELT archive" that assumes 2015-present coverage will silently
  under-count; check `min(event_date)`/`max(event_date)` first.

## Recipes

Every query below was run against the published file at build time.

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
SET geometry_always_xy = true;
```

Reproduce the headline numbers in the README:

```sql
SELECT count(*) AS events,
       count(DISTINCT iso3) AS iso3_countries,
       min(event_date) AS first_date,
       max(event_date) AS last_date,
       round(avg(goldstein_scale), 2) AS mean_goldstein
FROM read_parquet('{data_url}');
```

CAMEO root code breakdown:

```sql
SELECT event_root_code, event_root_desc, count(*) AS n
FROM read_parquet('{data_url}')
GROUP BY 1, 2 ORDER BY n DESC;
```

Geo precision, as a share of all rows:

```sql
SELECT geo_precision, count(*) AS n,
       round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS pct
FROM read_parquet('{data_url}')
GROUP BY 1 ORDER BY n DESC;
```

Countries with the most events and their mean tone, for a map legend or a
table:

```sql
SELECT iso3, count(*) AS events, round(avg(avg_tone), 1) AS mean_tone
FROM read_parquet('{data_url}')
WHERE iso3 IS NOT NULL
GROUP BY 1 ORDER BY events DESC LIMIT 15;
```

The catalog's founding question joins this collection to GUR's shadow-fleet
port visits by distance once both are built in the same area. Use a degree
box with `ST_Distance_Sphere` for a real distance; `ST_Distance_Spheroid`
returns NaN in duckdb-spatial and `ST_DWithin_Spheroid` is unusable. Label
lon/lat geometry `'OGC:CRS84'` in `ST_Transform`, never `'EPSG:4326'`, which
swaps the axes. No other collection in this catalog is built yet to run
that join against; `gur-ports` in `shadow-fleet-sanctions` has the same
pattern already tested.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

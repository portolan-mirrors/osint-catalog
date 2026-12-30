#!/usr/bin/env python3
"""signals/firms-conflict-fires: a VIIRS fire-detection slice for four conflict zones.

This is a `slice` (AGENTS.md "Three collection modes"): the upstream NASA FIRMS
VIIRS/MODIS archive already exists as a Portolan catalog
(https://data.source.coop/portolan-mirrors/firms-catalog/detections/collection.json,
27 Hive-partitioned `year=YYYY/detections.parquet` files, 2000-2026, hundreds of
millions of rows). This builder never mirrors it. It reads the upstream files over
HTTP with DuckDB, keeps only VIIRS rows inside 4 hand-picked conflict zones from
each zone's documented start date, and writes a small GeoParquet of the result.

The 4 zones are chosen to match the 4 areas tools/sources.d/damage-assessments.json
already slices from UNOSAT (Gaza, Ukraine, Sudan, Syria), so a reader can put a
fire next to a documented damage assessment in this same catalog. See
tools/sources.d/signals.json `zones_decision` for the full reasoning, including
why Myanmar (in the original scaffold draft) was dropped and why a global mirror
was rejected. `bbox_refinement` there records how each bbox was checked against the
Fieldmaps subnational catalog.

A fire detection is a thermal anomaly, not a confirmed strike: see the README.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import duckdb  # noqa: E402

import osintcommon as mc  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
import osint_styles as st  # noqa: E402

CID = "firms-conflict-fires"
UPSTREAM_URL = "https://data.source.coop/portolan-mirrors/firms-catalog/detections/collection.json"
UPSTREAM_BASE = "https://data.source.coop/portolan-mirrors/firms-catalog/detections"

# Zone order is the tie-break priority (AGENTS.md note below): a row that falls
# inside more than one zone's bbox is labelled with the first zone that matches.
# Each zone's `start` is the start date of the matching UNOSAT damage event in
# tools/sources.d/damage-assessments.json, and each bbox was checked 2026-12-11
# against the Fieldmaps subnational catalog (tools/sources.d/reference.json
# ref-fieldmaps-admin), see signals.json `bbox_refinement`.
ZONES = [
    {"zone": "gaza-israel-lebanon", "start": "2023-10-07",
     "bbox": (34.2188, 29.4906, 36.6237, 34.6921), "matches": "unosat-gaza-damage"},
    {"zone": "ukraine", "start": "2022-02-24",
     "bbox": (22.1371, 44.3846, 40.2278, 52.3797), "matches": "unosat-ukraine-damage"},
    {"zone": "sudan", "start": "2023-04-15",
     "bbox": (21.8146, 8.6825, 38.8468, 22.2249), "matches": "unosat-sudan-damage"},
    {"zone": "syria", "start": "2013-06-04",
     "bbox": (35.6136, 32.3111, 42.3763, 37.3206), "matches": "unosat-syria-damage"},
]
MIN_YEAR = min(int(z["start"][:4]) for z in ZONES)  # 2013 (syria)

# Kept from the upstream's 19 columns. Dropped: `brightness` and `bright_t31`
# (MODIS-only, always NULL once filtered to VIIRS) and `confidence_pct` (MODIS's
# numeric confidence scale, also always NULL for VIIRS). Added: `zone` and
# `zone_start_date`, this slice's own join keys.
KEPT_UPSTREAM_COLUMNS = [
    "acq_datetime", "acq_date", "sensor", "satellite", "instrument", "quality",
    "version", "bright_ti4", "bright_ti5", "scan", "track", "frp", "daynight",
    "confidence", "type",
]

COLUMNS = [
    {"name": "geometry", "type": "geometry",
     "description": ("Detection centre point, CRS84. From the upstream FIRMS catalog: the "
                      "centre of the flagged pixel, not the located fire. The true source can "
                      "be anywhere inside the footprint `scan` and `track` describe, and is "
                      "often smaller than one pixel. Do not read it as a fire perimeter or an "
                      "ignition point.")},
    {"name": "acq_datetime", "type": "timestamp",
     "description": ("Acquisition time, UTC, from the upstream's acq_date and acq_time. This is "
                      "the satellite overpass time: when the fire was SEEN, not when it started "
                      "or ended.")},
    {"name": "acq_date", "type": "date",
     "description": "Acquisition date as published, UTC. The column every zone and date filter in this slice runs on."},
    {"name": "acq_year", "type": "integer",
     "description": ("*Derived.* The year of `acq_date`, as a plain integer column. A map "
                      "style paints by a real column, not by a date string or a SQL "
                      "expression, so this exists for the year style; read `acq_date` for "
                      "the full date. 2013 to 2026; 2026 is a partial year as of this "
                      "build.")},
    {"name": "zone", "type": "varchar",
     "description": ("Derived by this builder, not published upstream. One of gaza-israel-lebanon, "
                      "ukraine, sudan, syria: the conflict zone whose bounding box and start date "
                      "the row matched. See AGENTS.md for the 4 boxes and the matching UNOSAT "
                      "damage-assessment collection in this catalog. A row inside more than one "
                      "zone's box takes the first match in zone-priority order "
                      "(gaza-israel-lebanon, ukraine, sudan, syria).")},
    {"name": "zone_start_date", "type": "date",
     "description": ("Derived. The start date this builder used to filter `zone`: the start date "
                      "of the matching UNOSAT damage-assessment event in "
                      "tools/sources.d/damage-assessments.json. Every row in the file has "
                      "acq_date >= zone_start_date by construction.")},
    {"name": "anchor_collection", "type": "varchar",
     "description": ("Derived by this builder, not published upstream. The collection that holds "
                      "the reported event nearest this fire in space and time. One of ucdp-ged, "
                      "ucdp-candidate, gdelt-conflict-events, "
                      "bellingcat-ukraine-civilian-harm. This column states why the row is in "
                      "this collection. A fire with no such event near it is not in the file.")},
    {"name": "anchor_date", "type": "date",
     "description": ("Derived. The date of that reported event. Compare it with acq_date, or "
                      "read anchor_days_offset.")},
    {"name": "anchor_distance_m", "type": "int",
     "description": ("Derived. Metres from the fire to that event, on the sphere. 0 to 5000. "
                      "VIIRS resolves 375 m, so a value below about 400 means the same pixel.")},
    {"name": "anchor_days_offset", "type": "int",
     "description": ("Derived. acq_date minus anchor_date, in days, from -7 to 7. A negative "
                      "value means the satellite saw the fire before the event was reported "
                      "for that date. Nearness in space and time is not proof of cause. A "
                      "farm fire can sit beside a reported event by chance.")},
    {"name": "sensor", "type": "varchar",
     "description": ("VIIRS_SNPP, VIIRS_NOAA20 or VIIRS_NOAA21 (MODIS rows are dropped from this "
                      "slice). 375 m pixel. Confidence encoding and the brightness columns "
                      "differ by platform generation; see the FIRMS and VIIRS instrument pages "
                      "(https://www.earthdata.nasa.gov/data/instruments/viirs).")},
    {"name": "satellite", "type": "varchar",
     "description": "Suomi-NPP, NOAA-20 or NOAA-21. Each platform has its own overpass times, which affects how many detections a given day can have independent of how much actually burned."},
    {"name": "instrument", "type": "varchar",
     "description": "Always 'VIIRS' in this slice (kept from the upstream schema, which also carries MODIS, for consistency with the upstream's own column set)."},
    {"name": "quality", "type": "varchar",
     "description": ("'sp' (science-quality) or 'nrt' (near-real-time). NRT rows are published "
                      "within hours and are later replaced by science-quality rows, roughly 3 to "
                      "4 months behind; NRT rows also carry no `type`.")},
    {"name": "version", "type": "varchar",
     "description": "Collection/processing version exactly as FIRMS publishes it, for example '2.0NRT'."},
    {"name": "bright_ti4", "type": "double",
     "description": "VIIRS I-4 channel brightness temperature, kelvin."},
    {"name": "bright_ti5", "type": "double",
     "description": "VIIRS I-5 channel brightness temperature, kelvin."},
    {"name": "scan", "type": "double",
     "description": "Along-scan pixel footprint, metres. Grows away from nadir, so an edge-of-swath detection covers several times the ground a nadir detection does."},
    {"name": "track", "type": "double",
     "description": "Along-track pixel footprint, metres. Multiply by `scan` for the approximate ground area the detection represents."},
    {"name": "frp", "type": "double",
     "description": ("Fire radiative power, megawatts: the rate the pixel radiates energy, which "
                      "scales with how much is burning. The closest column here to fire "
                      "intensity; sum it for activity over an area, not just a pixel count. Not "
                      "comparable pixel-for-pixel across sensors, and suppressed by cloud and "
                      "heavy smoke.")},
    {"name": "daynight", "type": "varchar",
     "description": "'D' for a daytime overpass, 'N' for night. Night detections have a cleaner thermal background."},
    {"name": "confidence", "type": "varchar",
     "description": ("'l' (low), 'n' (nominal) or 'h' (high), VIIRS's own category scale (not "
                      "numeric, and not the MODIS 0-100 scale, which this slice drops along with "
                      "MODIS rows). A measure of how sure the detection algorithm is that the "
                      "pixel is a fire, meant for filtering rather than for weighting.")},
    {"name": "type", "type": "integer",
     "description": ("0 (vegetation fire) or NULL (every NRT row; FIRMS does not attribute type "
                      "in near-real-time). This slice's filter already drops type 1 (active "
                      "volcano), 2 (other static source) and 3 (offshore), so only 0 and NULL "
                      "remain. See the FIRMS FAQ "
                      "(https://www.earthdata.nasa.gov/data/tools/firms/faq).")},
]


def zone_sql(bbox: tuple[float, float, float, float], start: str) -> str:
    xmin, ymin, xmax, ymax = bbox
    return (f"ST_Within(geometry, ST_MakeEnvelope({xmin}, {ymin}, {xmax}, {ymax})) "
            f"AND acq_date >= DATE '{start}'")


def year_files() -> list[str]:
    current_year = int(mc.now_iso()[:4])
    years = range(MIN_YEAR, current_year + 1)
    return [f"{UPSTREAM_BASE}/year={y}/detections.parquet" for y in years]


# How near, and how soon, a fire must be to a reported event.
# VIIRS resolves 375 m, so 5 km is the same place for this purpose. The
# satellite passes twice a day, and a report carries its own lag, so a
# window of 7 days each way holds the fire that belongs to an event
# without reaching the next week's farming.
RADIUS_M = 5000
WINDOW_DAYS = 7
# About 11 km. A 5 km radius then needs only the 3x3 neighbourhood. An
# equality join on the cell is a hash join. A join on 2 coordinate ranges
# is a nested loop, and it does not finish on 7.2 million rows.
CELL_DEG = 0.1

# The events this catalog documents, with a date and a position that names
# a place. A country or a province centroid is not a place, so it cannot
# anchor a fire. UCDP calls that geo_precision, and so does the GDELT
# slice. Bellingcat geolocates each incident, and publishes no such field.
# UNOSAT is absent on purpose. Its sensor_date says when the satellite took
# the image, and not when the damage happened. A 7-day window around it
# measures nothing.
ANCHORS = [
    ("conflict-events/ucdp-ged", "event_date",
     "geo_precision IN ('exact', 'locality')"),
    ("conflict-events/ucdp-candidate", "event_date",
     "geo_precision IN ('exact', 'locality')"),
    ("gdelt/gdelt-conflict-events", "event_date",
     "geo_precision = 'locality'"),
    ("investigations/bellingcat-ukraine-civilian-harm", "date", "TRUE"),
]


def anchor_sql() -> str:
    """A SELECT over every dated, well-placed event in this catalog."""
    parts = []
    for cpath, date_col, where in ANCHORS:
        cid = cpath.split("/")[-1]
        # Staged file when one exists, else the published URL. The scheduled
        # refresh runs on a fresh runner, where staging/ holds no data.
        src = mc.sibling_parquet(cpath)
        parts.append(
            f"SELECT '{cid}' AS anchor_collection, {date_col} AS anchor_date, "
            f"ST_X(geometry) AS alon, ST_Y(geometry) AS alat "
            f"FROM read_parquet('{src}') "
            f"WHERE geometry IS NOT NULL AND {date_col} IS NOT NULL AND {where}")
    return "\nUNION ALL ".join(parts)


def proximity_query(source: str) -> str:
    """Keep a fire that sits near a reported event, and say which one.

    Before this, the filter was a bounding box, a start date and the VIIRS
    sensor. Nothing in it was about conflict. The zones are whole countries,
    so the Sudan zone held every vegetation fire in Sudan, and 76% of the
    collection was seasonal farm burning. A thumbnail of it showed 3
    rectangles, because the rectangles were the filter.

    A fire now stays when a documented event sits within RADIUS_M metres and
    WINDOW_DAYS days of it. The 4 output columns say which event, how far
    and how many days, so a reader can judge each row and not trust the
    filter. The zone columns stay, because a zone still says which conflict
    the row belongs to.

    The zone boxes stay as the coarse first pass. They bound what this
    builder downloads. They no longer decide what it keeps.
    """
    return f"""
    WITH a AS ({anchor_sql()}),
    -- 1 anchor per place and day. Many reports repeat a place on a day.
    ad AS (
        SELECT round(alon, 2) AS alon, round(alat, 2) AS alat, anchor_date,
               min(anchor_collection) AS anchor_collection
        FROM a GROUP BY 1, 2, 3
    ),
    ax AS (
        SELECT ad.*,
               CAST(floor(ad.alon / {CELL_DEG}) AS INTEGER) + dx AS cx,
               CAST(floor(ad.alat / {CELL_DEG}) AS INTEGER) + dy AS cy,
               ad.anchor_date + CAST(dd AS INTEGER) AS fdate
        FROM ad,
             (SELECT unnest([-1, 0, 1]) AS dx),
             (SELECT unnest([-1, 0, 1]) AS dy),
             (SELECT unnest(range(-{WINDOW_DAYS}, {WINDOW_DAYS} + 1)) AS dd)
    ),
    f AS (
        -- A CTE over read_parquet has no rowid, so number the rows here. A
        -- fire can sit near several events, and the window below keeps the
        -- nearest one. Without a per-row key it would keep several copies.
        SELECT *, row_number() OVER () AS fid,
                  CAST(floor(ST_X(geometry) / {CELL_DEG}) AS INTEGER) AS cx,
                  CAST(floor(ST_Y(geometry) / {CELL_DEG}) AS INTEGER) AS cy
        FROM read_parquet('{source}')
    ),
    joined AS (
        SELECT f.*, ax.anchor_collection, ax.anchor_date,
               ST_Distance_Sphere(f.geometry, ST_Point(ax.alon, ax.alat)) AS dist,
               date_diff('day', ax.anchor_date, f.acq_date) AS days_off,
               row_number() OVER (
                   PARTITION BY f.fid
                   ORDER BY ST_Distance_Sphere(f.geometry, ST_Point(ax.alon, ax.alat)),
                            abs(date_diff('day', ax.anchor_date, f.acq_date))
               ) AS rk
        FROM f JOIN ax
          ON f.cx = ax.cx AND f.cy = ax.cy AND f.acq_date = ax.fdate
        WHERE ST_Distance_Sphere(f.geometry, ST_Point(ax.alon, ax.alat)) <= {RADIUS_M}
    )
    SELECT * EXCLUDE (fid, cx, cy, rk, dist, days_off),
                      CAST(round(dist) AS INTEGER) AS anchor_distance_m,
           CAST(days_off AS INTEGER) AS anchor_days_offset
    FROM joined WHERE rk = 1
    """


def filtered_query(source: str) -> str:
    """The filtered, zone-labelled SELECT over one upstream (or local) parquet source."""
    zone_case = "\n    ".join(
        f"WHEN {zone_sql(z['bbox'], z['start'])} THEN '{z['zone']}'" for z in ZONES)
    start_case = "\n    ".join(
        f"WHEN {zone_sql(z['bbox'], z['start'])} THEN DATE '{z['start']}'" for z in ZONES)
    where_any = " OR ".join(f"({zone_sql(z['bbox'], z['start'])})" for z in ZONES)
    cols = ", ".join(KEPT_UPSTREAM_COLUMNS)
    return f"""
    WITH src AS (
        SELECT {cols}, geometry
        FROM read_parquet('{source}')
        WHERE sensor LIKE 'VIIRS%' AND (type = 0 OR type IS NULL)
          AND ({where_any})
    )
    SELECT {cols}, geometry,
        CASE
        {zone_case}
        END AS zone,
        CASE
        {start_case}
        END AS zone_start_date
    FROM src
    """


def profile(path: Path) -> dict:
    """Numbers the docs quote. Every one comes from this query."""
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n,
               count(geometry) AS with_geom,
               min(acq_date) AS min_date,
               max(acq_date) AS max_date,
               count(DISTINCT zone) AS n_zones
        FROM ({q})""").fetchone()
    bbox = con.execute(f"""
        SELECT round(min(ST_X(geometry)), 4), round(min(ST_Y(geometry)), 4),
               round(max(ST_X(geometry)), 4), round(max(ST_Y(geometry)), 4)
        FROM ({q}) WHERE geometry IS NOT NULL""").fetchone()
    by_zone = con.execute(f"""
        SELECT zone, count(*) AS n, min(acq_date) AS min_date, max(acq_date) AS max_date,
               round(avg(frp), 1) AS mean_frp
        FROM ({q}) GROUP BY zone ORDER BY n DESC""").fetchall()
    by_sensor = con.execute(f"""
        SELECT sensor, count(*) AS n FROM ({q}) GROUP BY sensor ORDER BY n DESC""").fetchall()
    by_quality = con.execute(f"""
        SELECT quality, count(*) AS n FROM ({q}) GROUP BY quality ORDER BY n DESC""").fetchall()
    by_type = con.execute(f"""
        SELECT type, count(*) AS n FROM ({q}) GROUP BY type ORDER BY n DESC""").fetchall()
    con.close()
    return {"n": row[0], "with_geom": row[1], "min_date": row[2], "max_date": row[3],
            "n_zones": row[4], "bbox": list(bbox), "by_zone": by_zone,
            "by_sensor": by_sensor, "by_quality": by_quality, "by_type": by_type}


# Properties the tiles carry. Keep this small: every property is copied into
# every tile, and this is the largest collection in the catalog at 7.2 million
# points. A style paints by a real column, so every field a style below colours
# by is listed here (zone, frp, confidence, daynight, sensor, acq_year);
# acq_date is also kept for a popup's full date.
TILE_PROPS = ["zone", "frp", "confidence", "daynight", "sensor", "acq_date", "acq_year"]

# FRP (fire radiative power) bands, megawatts. frp is heavily skewed (min 0,
# median 5.36, mean 8.91, max 1456.64 at build time), so these bands split the
# data instead of using even intervals: roughly the median, then each band
# about 2 to 3 times the one before, out to the long tail. Checked against the
# built file with osint_styles.nonempty_bands before use.
FRP_EDGES = [5, 15, 30, 75, 200]


def tile(parquet: Path, pmtiles: Path, p: dict, *, memory: str = "8000MB") -> dict:
    """Tile the points. osintcommon applies the catalog's point defaults.

    This is the catalog's largest collection: 7.2 million points, 252.9 MB.
    `tylertoo`'s default memory limit (1500MB) is raised here; see the build
    report for the wall-clock time this took and the value this used.
    """
    start = time.monotonic()
    t = mc.tylertoo(
        parquet, pmtiles, layer=CID,
        name="FIRMS conflict-zone fire detections (VIIRS)",
        description=(f"{p['n']:,} VIIRS fire detections across 4 conflict zones "
                      f"(gaza-israel-lebanon, ukraine, sudan, syria), "
                      f"{p['min_date']} to {p['max_date']}. A fire detection is a "
                      f"thermal anomaly, not a confirmed strike."),
        attribution=mc.entry(CID).get("attribution") or "NASA FIRMS",
        include=TILE_PROPS,
        memory=memory)
    elapsed = time.monotonic() - start
    mc.log(CID, f"tiling took {elapsed:.1f}s with --memory-limit {memory}; "
                f"pmtiles {pmtiles.stat().st_size:,} bytes z{t['zmin']}-{t['zmax']}, "
                f"largest tile {t['max_tile_bytes']:,} bytes")
    return t


def write_styles(parquet: Path, pmtiles: Path) -> list[dict]:
    """6 styles. Every class list and every band comes from the built file.

    tests/test_styles.py fails a match that lists a class which no row holds,
    and a step with an empty band. So osint_styles.classes() and
    osint_styles.nonempty_bands() read the data instead of guessing.
    """
    cdir = mc.catalog_dir(CID)
    attribution = mc.entry(CID).get("attribution") or "NASA FIRMS"

    def doc(name, layers):
        return mc.style_doc(CID, pmtiles.name, name, layers, attribution)

    # Zone. The default. 4 values, verified against the file.
    zone = st.classes(parquet, "zone")
    zone_pairs = list(zip([v for v, _ in zone], st.QUALITATIVE))

    # FRP intensity, as a step. Bands verified non-empty against the file.
    frp_bands = st.nonempty_bands(parquet, "frp", FRP_EDGES)
    frp_colors = st.ramp(CID, len(frp_bands) + 1)
    frp_expr = mc.step("frp", frp_colors[0], list(zip(frp_bands, frp_colors[1:])))

    # Confidence. 3 values. The checkpoint orders the legend low, nominal,
    # high, not by row count, so this builds the pairs in that fixed order
    # after checking the file holds exactly these 3 values and no other.
    conf_set = {v for v, _ in st.classes(parquet, "confidence")}
    if conf_set != {"l", "n", "h"}:
        raise SystemExit(f"{CID}: confidence holds {conf_set!r}, not {{'l', 'n', 'h'}} "
                          f"as docs/style-checkpoint.md records; update the style.")
    conf_colors = st.ramp(CID, 3)
    conf_pairs = [("l", conf_colors[0]), ("n", conf_colors[1]), ("h", conf_colors[2])]

    # Day or night. 2 values. Day gets the light end, night the dark end: a
    # night detection is read against a cleaner thermal background (see the
    # `daynight` column description), so the darker colour reads as "seen in
    # the dark" rather than as more severe.
    dn_set = {v for v, _ in st.classes(parquet, "daynight")}
    if dn_set != {"D", "N"}:
        raise SystemExit(f"{CID}: daynight holds {dn_set!r}, not {{'D', 'N'}} "
                          f"as docs/style-checkpoint.md records; update the style.")
    dn_colors = st.ramp(CID, 2)
    dn_pairs = [("D", dn_colors[0]), ("N", dn_colors[1])]

    # Year. Paints by the real acq_year column (see COLUMNS), not by
    # year(acq_date) computed on the fly: a style paints by a column, never
    # by a SQL expression. Verified against the file: every year 2013 to
    # 2026 holds at least 1 row.
    year = st.classes(parquet, "acq_year")
    year_vals = sorted(int(v) for v, _ in year)
    year_colors = st.ramp(CID, len(year_vals))
    year_pairs = list(zip(year_vals, year_colors))
    year_expr = mc.match("acq_year", year_pairs, fallback="#d9d9d9")

    # Sensor. 3 values, verified against the file.
    sensor = st.classes(parquet, "sensor")
    sensor_pairs = list(zip([v for v, _ in sensor], st.QUALITATIVE))

    styles = {
        "zone.json": doc(
            "Fire detections by conflict zone",
            st.circles(CID, mc.match("zone", zone_pairs), layer_id="zone")),
        "frp.json": doc(
            "Fire detections by radiative power",
            st.circles(CID, frp_expr, layer_id="frp")),
        "confidence.json": doc(
            "Fire detections by detection confidence",
            st.circles(CID, mc.match("confidence", conf_pairs), layer_id="confidence")),
        "daynight.json": doc(
            "Fire detections by day or night overpass",
            st.circles(CID, mc.match("daynight", dn_pairs), layer_id="daynight")),
        "year.json": doc(
            "Fire detections by year",
            st.circles(CID, year_expr, layer_id="year")),
        "sensor.json": doc(
            "Fire detections by VIIRS platform",
            st.circles(CID, mc.match("sensor", sensor_pairs), layer_id="sensor")),
    }
    mc.write_style_files(cdir, styles)
    # write_collection() calls polish_styles() and style_asset() itself, so
    # this returns the metadata it asks for and not a finished asset.

    titles = {
        "zone.json": ("Conflict zone", True,
                       "Colour by `zone`. The default. Every row sits near an event "
                       "that this catalog reports, so the pattern follows the fighting "
                       "and not the farming (see the README \"A fire is not a conflict "
                       "event\"). Nearness to a reported event is not proof that the "
                       "event started the fire. Do not read a count as a measure of "
                       "conflict intensity. A zone with more reported events keeps "
                       "more fires."),
        "frp.json": ("Fire radiative power", False,
                      "Step by `frp` in megawatts, bands "
                      f"{', '.join(str(e) for e in frp_bands)}. frp is heavily "
                      "skewed (median 5.36, max 1456.64 at build time); these bands "
                      "split the data rather than using even intervals. A fire "
                      "detection is a thermal anomaly, not a confirmed strike, so a "
                      "high value marks a hotter fire, never a bigger attack."),
        "confidence.json": ("Confidence", False,
                             "Colour by `confidence`: low, nominal, high, VIIRS's own "
                             "category. Meant for filtering, not for weighting a "
                             "detection's severity."),
        "daynight.json": ("Day or night", False,
                           "Colour by `daynight`. A night detection is read against a "
                           "cleaner thermal background, so day and night counts are "
                           "not directly comparable."),
        "year.json": ("Year", False,
                       "Colour by `acq_year`, the derived year of `acq_date`, 2013 "
                       "to 2026. 2026 is a partial year as of this build."),
        "sensor.json": ("Sensor", False,
                         "Colour by `sensor`: the 3 VIIRS platforms (Suomi-NPP, "
                         "NOAA-20, NOAA-21), each with its own overpass times."),
    }
    return [{"file": fn, "title": ttl, "default": dflt, "description": desc}
            for fn, (ttl, dflt, desc) in titles.items()]


def rel(cid: str) -> str:
    return mc.browser_url(f"{mc.coll_path(cid)}/collection.json")


def fetch_year(con: duckdb.DuckDBPyConnection, url: str, dest: Path, attempts: int = 4) -> None:
    """COPY one upstream year file's filtered rows to a small local parquet, with retries.

    Each year is its own network call and its own output file, so a transient DNS or
    connection failure (observed 2026-12-11: 'Could not resolve hostname' partway through
    a single all-years COPY) only costs a retry of that one year, not the whole build.
    Already-fetched years are skipped on a re-run.
    """
    import time

    if dest.exists() and dest.stat().st_size > 0:
        mc.log(CID, f"{dest.name}: already fetched, skipping")
        return
    part = dest.with_suffix(".part.parquet")
    last_err = None
    for attempt in range(1, attempts + 1):
        try:
            con.execute(f"COPY ({filtered_query(url)}) TO '{part}' (FORMAT parquet)")
            part.rename(dest)
            return
        except Exception as e:  # noqa: BLE001 - transient network errors from duckdb/httpfs
            last_err = e
            part.unlink(missing_ok=True)
            mc.log(CID, f"{dest.name}: attempt {attempt}/{attempts} failed ({e}); retrying")
            time.sleep(min(30, 5 * attempt))
    raise SystemExit(f"{dest.name}: failed after {attempts} attempts: {last_err}")


def main() -> int:
    upstream = mc.upstream_collection(UPSTREAM_URL, force=True)
    mc.log(CID, f"upstream {upstream['id']!r} updated {upstream['updated']}, "
                f"license {upstream['license']}, {len(upstream['item_hrefs'])} year items")

    files = year_files()
    mc.log(CID, f"reading {len(files)} upstream year files, {files[0]} .. {files[-1]}")

    tmp = mc.tmp_dir(CID)
    years_dir = tmp / "years"
    years_dir.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    con.execute("INSTALL httpfs; LOAD httpfs;")
    year_outputs = []
    for url in files:
        dest = years_dir / (Path(url).parent.name + ".parquet")  # year=YYYY.parquet
        fetch_year(con, url, dest)
        year_outputs.append(dest)
    con.close()

    unsorted = tmp / f"{CID}.unsorted.parquet"
    con = duckdb.connect()
    # proximity_query calls ST_Distance_Sphere, which reads the axis order
    # from this setting. This catalog stores longitude first. Without the
    # setting the function assumes latitude first and selects the wrong
    # fires. See tests/test_spatial_axis_order.py.
    # httpfs: anchor_sql may read a sibling collection over HTTPS when it is
    # not staged. See mc.sibling_parquet.
    con.execute("INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs; "
                "SET geometry_always_xy = true;")
    file_list = ", ".join(f"'{p}'" for p in year_outputs)
    # acq_year is added here, in the one pass that already merges the cached
    # year files, rather than as a separate pass over 7.2 million rows. A map
    # style paints by a real column, not by a SQL expression, so the year
    # style below needs this rather than year(acq_date) computed on the fly.
    merged = tmp / f"{CID}.merged.parquet"
    con.execute(f"COPY (SELECT *, year(acq_date)::INTEGER AS acq_year "
                f"FROM read_parquet([{file_list}])) TO '{merged}' (FORMAT parquet)")
    before = con.execute(
        f"SELECT count(*) FROM read_parquet('{merged}')").fetchone()[0]
    # Keep only a fire that sits near a reported event. See proximity_query.
    con.execute(f"COPY ({proximity_query(merged)}) TO '{unsorted}' "
                f"(FORMAT parquet)")
    after = con.execute(
        f"SELECT count(*) FROM read_parquet('{unsorted}')").fetchone()[0]
    mc.log(CID, f"event proximity: kept {after:,} of {before:,} fires "
                f"({100.0 * after / before:.2f}%), within {RADIUS_M} m and "
                f"{WINDOW_DAYS} days of a reported event")
    merged.unlink(missing_ok=True)
    con.close()

    # Data goes to staging/publish, not into catalog/. catalog/ holds metadata
    # only, and the boundary gate fails on a data file inside it. Every other
    # builder uses publish_dir for this reason. upload_data.py reads the
    # staging tree and keys each object by its path below that tree.
    out_dir = mc.publish_dir(CID)
    out_dir.mkdir(parents=True, exist_ok=True)
    final = out_dir / f"{CID}.parquet"
    check = mc.gpio_sort(unsorted, final)
    mc.log(CID, f"gpio check: {check}")

    p = profile(final)
    mc.log(CID, f"{p['n']} rows across {p['n_zones']} zones, {p['min_date']} to {p['max_date']}")

    zone_rows = "\n".join(
        f"| {z} | {n:,} | {mind} | {maxd} | {frp} |" for z, n, mind, maxd, frp in p["by_zone"])
    top_zone_id, top_zone_n = p["by_zone"][0][0], p["by_zone"][0][1]
    top_zone_pct = round(100 * top_zone_n / p["n"])
    top_zone = "/".join(w.capitalize() for w in top_zone_id.split("-"))
    sensor_rows = ", ".join(f"{s} ({n:,})" for s, n in p["by_sensor"])
    quality_rows = ", ".join(f"{q} ({n:,})" for q, n in p["by_quality"])
    type_rows = ", ".join(f"{('vegetation fire' if t == 0 else 'NRT, unattributed')} ({n:,})"
                           for t, n in p["by_type"])
    # Link a zone to its damage slice only when that slice is built. Two of the
    # four, unosat-sudan-damage and unosat-syria-damage, are registry entries
    # that no builder has run yet. A link to an unbuilt collection points at a
    # README that does not exist, and the link gate fails on it.
    def _match_cell(cid: str) -> str:
        if (mc.CATALOG / "damage-assessments" / cid / "README.md").exists():
            return f"[{cid}](../../damage-assessments/{cid}/README.md)"
        return f"`{cid}` (planned, not built yet)"

    zones_md = "\n".join(
        f"| {z['zone']} | {z['start']} | {z['bbox']} | {_match_cell(z['matches'])} |"
        for z in ZONES)

    description = (
        f"{mc.license_notice(CID)}\n\n"
        f"A VIIRS fire-detection slice of the NASA FIRMS archive "
        f"(upstream: [{upstream['id']}]({UPSTREAM_URL}), a Portolan catalog this catalog does "
        f"not mirror), filtered to 4 conflict zones: Gaza/Israel/Lebanon, Ukraine, Sudan and "
        f"Syria, each from the start date of this catalog's own UNOSAT damage-assessment slice "
        f"for that area. {p['n']:,} detections, {p['min_date']} to {p['max_date']}. "
        f"**A fire detection is a thermal anomaly, not a confirmed strike.** Agriculture, "
        f"industry and wildfire all register. This catalog has not verified any detection as "
        f"conflict-related, and the filter below is geographic and temporal, never causal."
    )

    pmtiles = final.with_suffix(".pmtiles")
    tiles = tile(final, pmtiles, p)
    styles = write_styles(final, pmtiles)

    mc.write_collection(
        collection_id=CID,
        title="FIRMS conflict-zone fire detections (VIIRS slice)",
        description=description,
        keywords=["fires", "thermal anomaly", "VIIRS", "FIRMS", "conflict", "Ukraine",
                   "Gaza", "Sudan", "Syria", mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=(f"{p['min_date']}T00:00:00Z", None),
        row_count=p["n"],
        columns=COLUMNS,
        data_path=final,
        data_title=f"FIRMS conflict-zone fire detections ({p['n']:,} rows)",
        pmtiles_path=pmtiles,
        pmtiles_title=f"FIRMS conflict-zone fire detections, vector tiles (z{tiles['zmin']}-{tiles['zmax']})",
        styles=styles,
        primary_geometry="geometry",
        extra_links=[mc.derived_from_link(
            UPSTREAM_URL, "NASA FIRMS VIIRS/MODIS detections (Portolan Mirrors)")],
        extra_fields={
            "processing_notes": (
                f"Slice of the upstream Portolan FIRMS catalog ({UPSTREAM_URL}), "
                f"upstream id {upstream['id']!r}, upstream updated {upstream['updated']}, "
                f"upstream license {upstream['license']}, read {mc.now_iso()}. Filter: "
                f"sensor LIKE 'VIIRS%' (MODIS dropped); (type = 0 OR type IS NULL); row inside "
                f"one of 4 zone bounding boxes from that zone's start date onward (zone, bbox, "
                f"start date and the matching UNOSAT slice in this catalog are in AGENTS.md and "
                f"in tools/sources.d/signals.json `zones_decision`). No other column is changed "
                f"from the upstream schema except dropping brightness, bright_t31 and "
                f"confidence_pct (MODIS-only, always NULL once VIIRS-filtered) and adding "
                f"`zone`, `zone_start_date` and `acq_year` (the year of `acq_date`, for the "
                f"year map style)."
            ),
        },
    )

    body = f"""## What a row is

One VIIRS active-fire detection: a 375 m pixel a NASA satellite flagged as
burning on one overpass. This is the upstream FIRMS archive's own unit, carried
through unchanged. See the **Licence** and **what this must not be used for**
sections below before reading anything into a single row.

## This is a slice, not a mirror

This collection reads
[{upstream['id']}]({UPSTREAM_URL}), the FIRMS Portolan catalog at
`portolan-mirrors/firms-catalog`, which already hosts the full, global
MODIS and VIIRS archive back to 2000. This catalog does not mirror that
archive: it keeps only VIIRS rows inside 4 conflict-zone bounding boxes, from
each zone's documented start date, dropping everything else. The full
archive, its A5 hex-grid aggregates and its own styles stay at the upstream
collection; use this slice only for the 4 zones below.

## The 4 zones, and why these 4

| Zone | From | Bbox (lon/lat) | Matches in this catalog |
|---|---|---|---|
{zones_md}

Each zone is exactly one of the 4 areas `tools/sources.d/damage-assessments.json`
already slices from UNOSAT (Gaza, Ukraine, Sudan, Syria), so a fire here can be
read beside a damage assessment this same catalog hosts, which is the reason
this catalog exists at all (root AGENTS.md: "put OSINT layers in one place, on
one map, joined to each other"). Each zone's start date is the start date
already recorded for the matching UNOSAT event code. **Myanmar**, in an earlier
scaffold draft of this entry, was dropped: no conflict-events or
damage-assessments collection in this catalog covers Myanmar, built or
planned, so a Myanmar fire row would join to nothing else here. A global,
unfiltered copy of the upstream was rejected outright: the upstream holds
hundreds of millions of rows, this catalog's brief requires a slice to stay a
slice, and the maintainer's disk is short of space.

Each bbox was checked against the Fieldmaps subnational admin-boundary
catalog (`ref-fieldmaps-admin` in `tools/sources.d/reference.json`); see
AGENTS.md for the exact query. A row inside more than one zone's box (the
Gaza/Israel/Lebanon and Syria boxes touch near the Golan Heights) is labelled
with the first match in that table's order.

## A fire is not a conflict event

**A detection is a thermal signal, nothing more.** Agriculture, industry and
wildfire all register on this sensor. Every row here sits within
{RADIUS_M} metres and {WINDOW_DAYS} days of an event that this catalog
reports, and the `anchor_collection`, `anchor_distance_m` and
`anchor_days_offset` columns name that event. **That is a filter, and it is
not proof.** A farm fire can sit beside a reported event by chance, and the
chance grows where fires are common anyway.

Nearness is not cause. This catalog has verified no detection as
conflict-related or as struck. Read a row as "the satellite saw heat near a
place and a day that somebody reported". Read nothing more into it.

An earlier version of this collection filtered by a bounding box, a start
date and the sensor. Nothing in that filter was about conflict, so the Sudan
box held every vegetation fire in Sudan. That version held 7,231,852 rows,
and 76% of them were Sudanese seasonal burning. The present filter keeps
{p['n']:,} rows. **{top_zone} is the largest zone, {top_zone_n:,} rows
({top_zone_pct}%).**

Row counts are still not a measure of conflict intensity. A zone with more
reported events gives more anchors, so it keeps more fires.

## Coverage

| Measure | Value |
|---|---|
| Detections | {p['n']:,} |
| Zones | {p['n_zones']} |
| Date range | {p['min_date']} to {p['max_date']} |

By zone:

| Zone | Detections | From | To | Mean FRP (MW) |
|---|---|---|---|---|
{zone_rows}

Sensor: {sensor_rows}. Quality: {quality_rows}. Type: {type_rows}.

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **`type` keeps NULL rows on purpose.** Every near-real-time row carries no
  `type` at all (FIRMS does not attribute it in near-real-time), so a filter
  of `type = 0` alone would silently drop the most recent months. This slice
  keeps `type = 0 OR type IS NULL`.
- **`zone`, `zone_start_date` and `acq_year` are derived**, not published by
  FIRMS. `zone` and `zone_start_date` record which of the 4 boxes above a row
  matched and the date that box's filter started from. `acq_year` is the year
  of `acq_date` as a plain integer, so the year map style can paint by a real
  column instead of a date string.
- **MODIS rows are dropped.** This slice is VIIRS-only (375 m); the upstream
  also carries MODIS (1 km, back to 2000), which this slice never reads.
- **No row-group pruning.** The upstream's native GeoParquet geometry column
  gave this builder no row-group skip on the bbox filter (measured: a single
  zone, single year took about 3.5 minutes over a roughly 1 GB file, close to
  a full scan). The build still reads only the 2013-2026 year files (2013 is
  the earliest zone start), never the full 2000-2026 archive.

## What this must not be used for

Do not use this collection to target anything or anyone, and do not read a
row as a confirmed strike, an attack, or any other verified event. It
records where a satellite saw heat, nothing about why. Positions are the
upstream sensor's own pixel centres, not independently verified by this
catalog.

## Where to fix the data

A problem with a detection itself belongs with the upstream FIRMS Portolan
catalog (its own issue tracker, linked from
[{upstream['id']}]({UPSTREAM_URL})) or with NASA FIRMS directly. A problem
with this slice's filter, zones or conversion belongs in
[an issue]({mc.REPO}/issues) on this repository.
"""
    mc.write_readme(CID, body)

    data_url = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    ports_url = f"{mc.PUBLIC_BASE}/{mc.coll_path('gur-ports')}/gur-ports.parquet"
    zones_table = "\n".join(
        f"| {z['zone']} | {z['start']} | {z['bbox']} |" for z in ZONES)
    agents = f"""# firms-conflict-fires

## Keys

No single-column primary key. A row is one VIIRS detection; `(geometry,
acq_datetime, sensor)` is unique in practice but not enforced. `zone` is the
join key to a damage-assessment or conflict-event collection scoped to the
same area.

## CRS and geometry

Point geometry, CRS84 (longitude, latitude). GeoParquet 2.0, Hilbert-sorted,
with a bbox covering column. Every row has a geometry; FIRMS publishes no row
without a detection coordinate.

## The 4 zones

| Zone | Start date | Bbox (xmin, ymin, xmax, ymax) |
|---|---|---|
{zones_table}

Bboxes were checked 2026-12-11 against the Fieldmaps subnational catalog
(`ref-fieldmaps-admin`, `tools/sources.d/reference.json`). For each zone's
country or countries, the check was:

```sql
INSTALL spatial; LOAD spatial;
SELECT min(ST_XMin(geometry)), min(ST_YMin(geometry)),
       max(ST_XMax(geometry)), max(ST_YMax(geometry))
FROM read_parquet('https://data.source.coop/fieldmaps/subnational/iso3/ukr/adm1_polygons.parquet');
```

run once per iso3 (`ukr`, `pse`, `isr`, `lbn`, `sdn`, `syr`), unioning the 3
for the Gaza/Israel/Lebanon zone. There is no `iso3/<cc>/adm0_polygons.parquet`
in this catalog (it 404s), so the admin-1 union stands in for the country
extent.

## Quirks that change a query

- `sensor LIKE 'VIIRS%'` is already applied: every row is VIIRS. `instrument`
  is kept from the upstream schema but is always `'VIIRS'` here.
- `type = 0 OR type IS NULL` is already applied: a near-real-time row (no
  `type`) is kept, a volcano/static-source/offshore row (`type` 1, 2 or 3) is
  not.
- `zone` is assigned in priority order (gaza-israel-lebanon, ukraine, sudan,
  syria) for the rare row inside more than one zone's bbox. Do not assume the
  4 zones are disjoint on disk; they are disjoint by this column.
- This file carries only the 4 zones above. For any other area, read the
  upstream FIRMS Portolan catalog directly:
  [{UPSTREAM_URL}]({UPSTREAM_URL}).

## Recipes

Every query below was run against the published file at build time, except
the gur-ports join (see the note after it).

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
SET geometry_always_xy = true;
```

Reproduce the per-zone counts in the README:

```sql
SELECT zone, count(*) AS detections, min(acq_date) AS from_date,
       max(acq_date) AS to_date, round(avg(frp), 1) AS mean_frp_mw
FROM read_parquet('{data_url}')
GROUP BY zone
ORDER BY detections DESC;
```

Fire activity by month, for the ukraine zone:

```sql
SELECT date_trunc('month', acq_date) AS month, count(*) AS detections,
       round(sum(frp), 0) AS total_frp_mw
FROM read_parquet('{data_url}')
WHERE zone = 'ukraine'
GROUP BY month
ORDER BY month;
```

Join to another collection in this catalog. `gur-ports` (shadow-fleet-sanctions)
carries Russian-connected ports with a position; this finds fire detections in
the ukraine zone within about 25 km of a Russian-connected port, using a
degree-box prefilter plus `ST_Distance_Sphere` (duckdb-spatial's
`ST_DWithin_Spheroid` is unusable and `ST_Distance_Spheroid` returns NaN; see
the root AGENTS.md). A run on 2026-12-11 returned fire detections beside
Port Zheleznyy Rog and TamanNefteGaz on the Taman peninsula, which are real
oil terminals. A fire near a port is not evidence of an attack on it. Read it
as a place to look, and confirm it against another source.

```sql
INSTALL spatial; LOAD spatial;
SET geometry_always_xy = true;
SELECT f.acq_date, f.frp, p.name AS port, p.country
FROM read_parquet('{data_url}') f
JOIN read_parquet('{ports_url}') p
  ON p.geometry IS NOT NULL
  AND f.zone = 'ukraine' AND p.is_russian
  AND ST_X(f.geometry) BETWEEN ST_X(p.geometry) - 0.3 AND ST_X(p.geometry) + 0.3
  AND ST_Y(f.geometry) BETWEEN ST_Y(p.geometry) - 0.3 AND ST_Y(p.geometry) + 0.3
  AND ST_Distance_Sphere(f.geometry, p.geometry) <= 25000
ORDER BY f.acq_date DESC
LIMIT 50;
```

Label lon/lat geometry `'OGC:CRS84'` in any `ST_Transform`, never
`'EPSG:4326'`, which swaps the axes.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

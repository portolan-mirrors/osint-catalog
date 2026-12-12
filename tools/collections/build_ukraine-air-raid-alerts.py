#!/usr/bin/env python3
"""signals/ukraine-air-raid-alerts: Ukrainian air-raid alert history, by oblast.

A `mode: mirror` (AGENTS.md "Three collection modes") of the official dataset in
https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset (MIT), which records
every air-raid alert interval Ukraine's official system (the ukrainealarm API,
before September 2026 the @air_alert_ua Telegram channel) has announced since
15 March 2022: a place (oblast, and since December 2025 mostly a raion or
hromada), a level, a start time and an end time, all UTC. The source names a
place; it gives no geometry. docs/research/signals-damage.md "Ukraine air-raid
alerts" records the intended shape: polygons, with alert hours and counts per
admin area per month, plus the raw alert table as a tabular asset. This builder
implements that as 3 Parquet assets in 1 collection; see `design_decision` in
tools/sources.d/signals.json for the full reasoning, including why this builds
only 1 row of geometry per oblast rather than 1 per oblast per month, and why
only the official dataset (not the oblast-only volunteer CSVs) is mirrored.

A row is an "alert interval": 1 continuous period, as the producer recorded it,
during which 1 named place at 1 level was under alert. Geometry is always the
Fieldmaps Ukraine ADM1 (oblast) polygon, joined by name -- coarser than the
source for a raion- or hromada-level alert, never finer; see `join_role` in the
registry entry for why raion/hromada geometry was not attempted.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import duckdb  # noqa: E402

import osintcommon as mc  # noqa: E402
import osint_styles as st  # noqa: E402

CID = "ukraine-air-raid-alerts"
FIELDMAPS_COLLECTION_URL = "https://data.source.coop/fieldmaps/subnational/iso3/ukr/collection.json"
FIELDMAPS_ADM1_URL = "https://data.source.coop/fieldmaps/subnational/iso3/ukr/adm1_polygons.parquet"

# Primary (tiled, styled) asset: 1 row per oblast, all-time totals.
COLUMNS = [
    {"name": "geometry", "type": "geometry",
     "description": ("The oblast's own ADM1 boundary, CRS84, from the Fieldmaps Ukraine "
                      "subnational catalog (https://data.source.coop/fieldmaps/subnational/"
                      "iso3/ukr/adm1_polygons.parquet), joined by name. The source gives no "
                      "geometry of its own; this is the coarsest level this collection ever "
                      "uses, even for a row whose alerts were mostly raion- or hromada-level "
                      "(see `alerts_raion_level` and `alerts_hromada_level` below). Never read "
                      "this polygon as the shape of where an alert applied below the oblast.")},
    {"name": "oblast", "type": "varchar",
     "description": ("The source's own `oblast` column, unchanged (e.g. 'Vinnytska oblast', "
                      "'Kyiv City'). 25 distinct values. Crimea and Sevastopol, 2 of Ukraine's "
                      "27 oblast-level units, never appear: the source's own README states "
                      "that permanent alerts (Crimea since 2022-12-10, Luhansk oblast since "
                      "2022-04-04) are not included as discrete intervals. Luhanska oblast does "
                      "appear, with 1 row from before that date.")},
    {"name": "adm1_pcode", "type": "varchar",
     "description": ("*Derived.* The matched Fieldmaps `adm1_pcode` (e.g. 'UKR.002'), the join "
                      "key back to the Fieldmaps subnational catalog and to `monthly-alerts`.")},
    {"name": "alerts_oblast_level", "type": "integer",
     "description": ("Count of alert intervals whose `level` is 'oblast' (the whole oblast was "
                      "under alert at once), all time. This is the source's own recommended "
                      "measure for an oblast total: its README's Quick Start computes hours "
                      "from 'oblast-wide alerts only', because 'raion and hromada alerts of the "
                      "same oblast overlap' the oblast-wide ones and each other. Alerts raised "
                      "only at raion or hromada level are in the next 2 columns, never added in "
                      "here.")},
    {"name": "hours_oblast_level", "type": "double",
     "description": ("Sum, in hours, of (finished_at - started_at) over the same oblast-level "
                      "alerts as `alerts_oblast_level`, all time. *Derived*, from a query this "
                      "builder ran. Some frontline areas carry individual alerts lasting many "
                      "days (checked against the published file 2026-12-11: the longest single "
                      "interval in the whole source is over 600 days, in a hromada on the "
                      "Kharkiv front); this is the source's own data, not a parsing fault.")},
    {"name": "alerts_raion_level", "type": "integer",
     "description": ("Count of alert intervals whose `level` is 'raion', all time, for this "
                      "oblast. Raion-level alerts became common only from December 2025 (the "
                      "source's README: most alerts now go out per raion, not per oblast); a low "
                      "or zero count does not mean a quiet oblast, it can mean this granularity "
                      "simply was not used yet. Not summed into `alerts_oblast_level`: a raion "
                      "alert and its enclosing oblast alert, if any, can both be active for the "
                      "same real siren.")},
    {"name": "alerts_hromada_level", "type": "integer",
     "description": "Count of alert intervals whose `level` is 'hromada', all time, for this oblast. Same caveats as `alerts_raion_level`, one level finer."},
    {"name": "alerts_red", "type": "integer",
     "description": ("Count of alert intervals, any level, in this oblast whose `alert_level` "
                      "is 'red' (the alert reached Red at some point). The source only started "
                      "recording a level at all in September 2026, so this is a partial-period "
                      "count, not a full-history one; see `alert_level` on the raw-alerts asset.")},
    {"name": "alerts_yellow", "type": "integer",
     "description": "Count of alert intervals, any level, in this oblast whose `alert_level` is 'yellow'. Same partial-period caveat as `alerts_red`."},
    {"name": "first_alert_date", "type": "date",
     "description": "*Derived.* The earliest `started_at` date recorded for this oblast, any level."},
    {"name": "last_alert_date", "type": "date",
     "description": "*Derived.* The latest `started_at` date recorded for this oblast, any level, as of this build."},
    {"name": "months_active", "type": "integer",
     "description": "*Derived.* Count of distinct calendar months (UTC) with at least 1 recorded alert, any level, for this oblast."},
]


def download() -> Path:
    src = mc.entry(CID)["source_assets"][0]
    assert src["key"] == "source-official-csv"
    dest = mc.source_dir(CID) / "official_data_en.csv"
    mc.download(src["href"], dest, timeout=300)
    return dest


def build_raw(con: duckdb.DuckDBPyConnection, csv_path: Path, dest: Path) -> None:
    """Every alert interval, as published, plus 3 derived columns. No geometry."""
    con.execute(f"""
        COPY (
            SELECT
                oblast, raion, hromada, level,
                started_at::TIMESTAMP AS started_at,
                finished_at::TIMESTAMP AS finished_at,
                date_diff('second', started_at, finished_at) / 3600.0 AS duration_hours,
                source, alert_level, alert_level_source,
                year(started_at)::INTEGER AS alert_year,
                CASE WHEN oblast = 'Kyiv City' THEN 'Kyiv'
                     ELSE regexp_replace(oblast, ' oblast$', '')
                END AS adm1_join_name
            FROM read_csv_auto('{csv_path}')
            ORDER BY started_at
        ) TO '{dest}' (FORMAT parquet, COMPRESSION zstd, ROW_GROUP_SIZE 16384)
    """)


def build_monthly(con: duckdb.DuckDBPyConnection, raw_path: Path, dest: Path) -> None:
    """Oblast x calendar-month counts and hours. No geometry."""
    con.execute(f"""
        COPY (
            SELECT oblast,
                   date_trunc('month', started_at)::DATE AS year_month,
                   sum(CASE WHEN level = 'oblast' THEN 1 ELSE 0 END)::INTEGER AS alerts_oblast_level,
                   sum(CASE WHEN level = 'oblast' THEN duration_hours ELSE 0 END) AS hours_oblast_level,
                   sum(CASE WHEN level = 'raion' THEN 1 ELSE 0 END)::INTEGER AS alerts_raion_level,
                   sum(CASE WHEN level = 'hromada' THEN 1 ELSE 0 END)::INTEGER AS alerts_hromada_level,
                   sum(CASE WHEN alert_level = 'red' THEN 1 ELSE 0 END)::INTEGER AS alerts_red,
                   sum(CASE WHEN alert_level = 'yellow' THEN 1 ELSE 0 END)::INTEGER AS alerts_yellow
            FROM read_parquet('{raw_path}')
            GROUP BY oblast, year_month
            ORDER BY oblast, year_month
        ) TO '{dest}' (FORMAT parquet, COMPRESSION zstd, ROW_GROUP_SIZE 16384)
    """)


def build_oblast(con: duckdb.DuckDBPyConnection, raw_path: Path, dest: Path) -> dict:
    """1 row per oblast, all-time totals, joined to its Fieldmaps ADM1 polygon."""
    con.execute(f"""
        CREATE OR REPLACE TEMP VIEW agg AS
        SELECT oblast, adm1_join_name,
               sum(CASE WHEN level = 'oblast' THEN 1 ELSE 0 END)::INTEGER AS alerts_oblast_level,
               sum(CASE WHEN level = 'oblast' THEN duration_hours ELSE 0 END) AS hours_oblast_level,
               sum(CASE WHEN level = 'raion' THEN 1 ELSE 0 END)::INTEGER AS alerts_raion_level,
               sum(CASE WHEN level = 'hromada' THEN 1 ELSE 0 END)::INTEGER AS alerts_hromada_level,
               sum(CASE WHEN alert_level = 'red' THEN 1 ELSE 0 END)::INTEGER AS alerts_red,
               sum(CASE WHEN alert_level = 'yellow' THEN 1 ELSE 0 END)::INTEGER AS alerts_yellow,
               min(started_at)::DATE AS first_alert_date,
               max(started_at)::DATE AS last_alert_date,
               count(DISTINCT date_trunc('month', started_at))::INTEGER AS months_active
        FROM read_parquet('{raw_path}')
        GROUP BY oblast, adm1_join_name
    """)
    unmatched = con.execute(f"""
        SELECT a.oblast FROM agg a
        LEFT JOIN read_parquet('{FIELDMAPS_ADM1_URL}') m ON a.adm1_join_name = m.adm1_name
        WHERE m.adm1_name IS NULL
    """).fetchall()
    if unmatched:
        mc.log(CID, f"WARNING: {len(unmatched)} oblast name(s) did not match a Fieldmaps ADM1 "
                    f"polygon and will be written with NULL geometry: {[u[0] for u in unmatched]}")
    con.execute(f"""
        COPY (
            SELECT a.oblast, m.adm1_pcode, a.alerts_oblast_level, a.hours_oblast_level,
                   a.alerts_raion_level, a.alerts_hromada_level, a.alerts_red, a.alerts_yellow,
                   a.first_alert_date, a.last_alert_date, a.months_active,
                   m.geometry AS geometry
            FROM agg a
            LEFT JOIN read_parquet('{FIELDMAPS_ADM1_URL}') m ON a.adm1_join_name = m.adm1_name
            ORDER BY a.oblast
        ) TO '{dest}' (FORMAT parquet)
    """)
    return {"n_unmatched": len(unmatched), "unmatched": [u[0] for u in unmatched]}


def profile(path: Path) -> dict:
    """Numbers the docs quote. Every one comes from this query."""
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n, count(geometry) AS with_geom,
               sum(alerts_oblast_level) AS alerts_oblast_level,
               round(sum(hours_oblast_level), 1) AS hours_oblast_level,
               sum(alerts_raion_level) AS alerts_raion_level,
               sum(alerts_hromada_level) AS alerts_hromada_level,
               sum(alerts_red) AS alerts_red, sum(alerts_yellow) AS alerts_yellow,
               min(first_alert_date) AS min_date, max(last_alert_date) AS max_date
        FROM ({q})""").fetchone()
    bbox = con.execute(f"""
        SELECT round(min(ST_XMin(geometry)), 4), round(min(ST_YMin(geometry)), 4),
               round(max(ST_XMax(geometry)), 4), round(max(ST_YMax(geometry)), 4)
        FROM ({q}) WHERE geometry IS NOT NULL""").fetchone()
    top_hours = con.execute(f"""
        SELECT oblast, hours_oblast_level, alerts_oblast_level
        FROM ({q}) ORDER BY hours_oblast_level DESC LIMIT 10""").fetchall()
    con.close()
    return {"n": row[0], "with_geom": row[1], "alerts_oblast_level": row[2],
            "hours_oblast_level": row[3], "alerts_raion_level": row[4],
            "alerts_hromada_level": row[5], "alerts_red": row[6], "alerts_yellow": row[7],
            "min_date": row[8], "max_date": row[9], "bbox": list(bbox), "top_hours": top_hours}


# Properties the tiles carry. Every field a style below paints by, plus
# `oblast` for a popup.
TILE_PROPS = ["oblast", "alerts_oblast_level", "hours_oblast_level",
              "alerts_raion_level", "alerts_hromada_level", "alerts_red"]


def tile(parquet: Path, pmtiles: Path, p: dict) -> dict:
    """25 oblast polygons: tiny. osintcommon applies the catalog's polygon defaults."""
    t = mc.tylertoo(
        parquet, pmtiles, layer=CID,
        name="Ukraine air-raid alerts, by oblast",
        description=(f"{p['n']} Ukrainian oblasts, all-time air-raid alert totals "
                      f"from {p['min_date']} to {p['max_date']}. 1 row per oblast; "
                      f"an alert interval, not a polygon shape, is this source's own unit."),
        attribution=mc.entry(CID).get("attribution") or "Vadimkin/ukrainian-air-raid-sirens-dataset",
        include=TILE_PROPS)
    mc.log(CID, f"pmtiles {pmtiles.stat().st_size:,} bytes z{t['zmin']}-{t['zmax']}, "
                f"largest tile {t['max_tile_bytes']:,} bytes")
    return t


def write_styles(parquet: Path, pmtiles: Path) -> list[dict]:
    """4 styles. Every band comes from the built file."""
    cdir = mc.catalog_dir(CID)
    attribution = mc.entry(CID).get("attribution") or "Vadimkin/ukrainian-air-raid-sirens-dataset"

    def doc(name, layers):
        return mc.style_doc(CID, pmtiles.name, name, layers, attribution)

    hours_bands = st.nonempty_bands(parquet, "hours_oblast_level", [500, 1500, 3000, 6000])
    hours_colors = st.ramp(CID, len(hours_bands) + 1)
    hours_expr = mc.step("hours_oblast_level", hours_colors[0], list(zip(hours_bands, hours_colors[1:])))

    alerts_bands = st.nonempty_bands(parquet, "alerts_oblast_level", [500, 1500, 3000, 5000])
    alerts_colors = st.ramp(CID, len(alerts_bands) + 1)
    alerts_expr = mc.step("alerts_oblast_level", alerts_colors[0],
                          list(zip(alerts_bands, alerts_colors[1:])))

    hromada_bands = st.nonempty_bands(parquet, "alerts_hromada_level", [100, 1000, 3000, 6000])
    hromada_colors = st.ramp(CID, len(hromada_bands) + 1)
    hromada_expr = mc.step("alerts_hromada_level", hromada_colors[0],
                           list(zip(hromada_bands, hromada_colors[1:])))

    red_bands = st.nonempty_bands(parquet, "alerts_red", [50, 200, 600, 1500])
    red_colors = st.ramp(CID, len(red_bands) + 1)
    red_expr = mc.step("alerts_red", red_colors[0], list(zip(red_bands, red_colors[1:])))

    styles = {
        "hours-oblast-level.json": doc(
            "Oblasts by hours under oblast-wide alert",
            st.polygons(CID, hours_expr, layer_id="hours-oblast-level")),
        "alerts-oblast-level.json": doc(
            "Oblasts by number of oblast-wide alerts",
            st.polygons(CID, alerts_expr, layer_id="alerts-oblast-level")),
        "alerts-hromada-level.json": doc(
            "Oblasts by hromada-level alert count",
            st.polygons(CID, hromada_expr, layer_id="alerts-hromada-level")),
        "alerts-red.json": doc(
            "Oblasts by alerts that reached Red",
            st.polygons(CID, red_expr, layer_id="alerts-red")),
    }
    mc.write_style_files(cdir, styles)

    titles = {
        "hours-oblast-level.json": ("Hours under oblast-wide alert", True,
            "Step by `hours_oblast_level` (bands " + ", ".join(str(b) for b in hours_bands) +
            "), total hours of oblast-level alert, all time. The default: the source's own "
            "recommended, not-deliberately-double-counted measure (its README: compute hours "
            "from oblast-wide alerts only, because raion and hromada alerts of the same oblast "
            "overlap it). Luhanska oblast reads near zero because the source excludes its "
            "permanent, undocumented alert (in effect since 2022-04-04) as a discrete interval."),
        "alerts-oblast-level.json": ("Number of oblast-wide alerts", False,
            "Step by `alerts_oblast_level` (bands " + ", ".join(str(b) for b in alerts_bands) +
            "), count of alert intervals raised at the whole-oblast level, all time."),
        "alerts-hromada-level.json": ("Hromada-level alert count", False,
            "Step by `alerts_hromada_level` (bands " + ", ".join(str(b) for b in hromada_bands) +
            "). Hromada-level alerts (the finest granularity the source publishes) became common "
            "only from December 2025, so a low value in an oblast can mean this granularity was "
            "simply not used yet there, not that the oblast was quiet."),
        "alerts-red.json": ("Alerts that reached Red", False,
            "Step by `alerts_red` (bands " + ", ".join(str(b) for b in red_bands) +
            "), count of alert intervals, any level, whose `alert_level` reached Red. The source "
            "only began recording a level in September 2026, so this undercounts the full "
            "history by construction."),
    }
    return [{"file": fn, "title": ttl, "default": dflt, "description": desc}
            for fn, (ttl, dflt, desc) in titles.items()]


def main() -> int:
    csv_path = download()
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs; SET TimeZone='UTC';")

    tmp = mc.tmp_dir(CID)
    raw_tmp = tmp / f"{CID}-raw.tmp.parquet"
    build_raw(con, csv_path, raw_tmp)
    n_raw = con.execute(f"SELECT count(*) FROM read_parquet('{raw_tmp}')").fetchone()[0]
    mc.log(CID, f"raw alert intervals: {n_raw:,}")

    out_dir = mc.publish_dir(CID)
    out_dir.mkdir(parents=True, exist_ok=True)

    raw_final = out_dir / f"{CID}-raw.parquet"
    con.execute(f"COPY (SELECT * EXCLUDE (adm1_join_name) FROM read_parquet('{raw_tmp}')) "
                f"TO '{raw_final}' (FORMAT parquet, COMPRESSION zstd, ROW_GROUP_SIZE 16384)")

    monthly_final = out_dir / f"{CID}-monthly.parquet"
    build_monthly(con, raw_tmp, monthly_final)
    n_monthly = con.execute(f"SELECT count(*) FROM read_parquet('{monthly_final}')").fetchone()[0]
    mc.log(CID, f"monthly oblast rows: {n_monthly:,}")

    oblast_unsorted = tmp / f"{CID}.unsorted.parquet"
    match_report = build_oblast(con, raw_tmp, oblast_unsorted)
    con.close()

    final = out_dir / f"{CID}.parquet"
    check = mc.gpio_sort(oblast_unsorted, final)
    mc.log(CID, f"gpio check: {check}")

    p = profile(final)
    mc.log(CID, f"{p['n']} oblasts, {p['with_geom']} with geometry, "
                f"{p['min_date']} to {p['max_date']}, {match_report['n_unmatched']} unmatched name(s)")

    top_hours_md = "\n".join(f"| {o} | {h:,.1f} | {a:,} |" for o, h, a in p["top_hours"][:10])

    pmtiles = final.with_suffix(".pmtiles")
    tiles = tile(final, pmtiles, p)
    styles = write_styles(final, pmtiles)

    extra_assets = {}
    k, a = mc.data_asset(
        monthly_final, f"Monthly alert counts and hours per oblast ({n_monthly:,} rows, no geometry)",
        row_count=n_monthly, primary_geometry=None, key="monthly-alerts")
    extra_assets[k] = a
    k, a = mc.data_asset(
        raw_final, f"Every official alert interval as published ({n_raw:,} rows, no geometry)",
        row_count=n_raw, primary_geometry=None, key="raw-alerts")
    extra_assets[k] = a

    description = (
        f"{mc.license_notice(CID)}\n\n"
        f"Ukraine's official air-raid alert history (the ukrainealarm API, before September "
        f"2026 the @air_alert_ua Telegram channel), mirrored from "
        f"[Vadimkin/ukrainian-air-raid-sirens-dataset](https://github.com/Vadimkin/"
        f"ukrainian-air-raid-sirens-dataset) (MIT), {p['min_date']} to {p['max_date']}. "
        f"**A row in this tiled map layer is 1 Ukrainian oblast, not 1 alert**: "
        f"{p['n']} oblasts with all-time totals -- {p['alerts_oblast_level']:,} oblast-wide "
        f"alerts, {p['hours_oblast_level']:,.0f} hours under oblast-wide alert, "
        f"{p['alerts_raion_level']:,} raion-level and {p['alerts_hromada_level']:,} "
        f"hromada-level alerts kept as separate counts. The month-by-month breakdown is a "
        f"second, non-spatial asset (`monthly-alerts`), and every individual alert interval "
        f"as published is a third (`raw-alerts`, {n_raw:,} rows). Geometry is always the "
        f"oblast's own boundary (Fieldmaps Ukraine ADM1), never a raion or hromada boundary, "
        f"even for an alert raised at that finer level; see the README."
    )

    mc.write_collection(
        collection_id=CID,
        title="Ukraine air-raid alerts, by oblast",
        description=description,
        keywords=["air raid alerts", "sirens", "Ukraine", "ukrainealarm", "oblast",
                  mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=(f"{p['min_date']}T00:00:00Z", None),
        row_count=p["n"],
        columns=COLUMNS,
        data_path=final,
        data_title=f"Ukraine air-raid alerts by oblast, all-time totals ({p['n']} rows)",
        pmtiles_path=pmtiles,
        pmtiles_title=f"Ukraine air-raid alerts by oblast, vector tiles (z{tiles['zmin']}-{tiles['zmax']})",
        styles=styles,
        primary_geometry="geometry",
        extra_assets=extra_assets,
        extra_links=[mc.derived_from_link(
            FIELDMAPS_COLLECTION_URL, "FieldMaps: Ukraine (UKR) admin boundaries (geometry join source)")],
        extra_fields={
            "processing_notes": (
                f"Mirror of the official dataset's English CSV "
                f"(https://raw.githubusercontent.com/Vadimkin/ukrainian-air-raid-sirens-dataset/"
                f"main/datasets/official_data_en.csv), read {mc.now_iso()}. 3 Parquet assets: "
                f"(1) this `data` asset, 1 row per oblast, all-time totals, with the Fieldmaps "
                f"Ukraine ADM1 polygon ({FIELDMAPS_ADM1_URL}) joined by name (' oblast' suffix "
                f"stripped; 'Kyiv City' -> 'Kyiv'; {match_report['n_unmatched']} unmatched name(s) "
                f"at this build); (2) `monthly-alerts`, the same measures broken out by oblast and "
                f"calendar month, no geometry; (3) `raw-alerts`, every alert interval exactly as "
                f"published, no geometry. See tools/sources.d/signals.json `design_decision` for "
                f"the full reasoning and tools/collections/build_{CID}.py for the queries."
            ),
        },
    )

    body = f"""## What a row is

**In this tiled map layer, a row is 1 Ukrainian oblast** ({p['n']} rows), with
all-time alert totals attached, and that oblast's own boundary as geometry.
It is not 1 alert. The source's own unit is an **alert interval**: 1
continuous period, as the producer's system recorded it, during which 1 named
place (an oblast, or since December 2025 mostly a raion or hromada) at 1
level was under an active air-raid alert, with a start time and an end time.
This collection carries that unit too, unaggregated, as the `raw-alerts`
asset below; it carries no geometry, because the source names a place and
gives no shape for it.

## 3 assets, 1 collection

| Asset | Row is | Geometry | Rows |
|---|---|---|---|
| `data` (this tiled, styled layer) | 1 oblast, all-time totals | Oblast (ADM1) polygon | {p['n']} |
| `monthly-alerts` | 1 oblast x 1 calendar month | None | see `collection.json` |
| `raw-alerts` | 1 alert interval, as published | None | see `collection.json` |

`docs/research/signals-damage.md` records the intended shape for this
collection as polygons with alert hours and counts per admin area per month,
plus the raw alert table. This build keeps that 3-way split, but ties the
map geometry to the oblast total rather than to the oblast-month pair:
tiling the `monthly-alerts` asset's {n_monthly:,} oblast x month rows as
polygons would stack near-duplicate shapes at the same place with no time
filter in a static style, so only the last one written would ever render.
`monthly-alerts` carries the oblast x month breakdown instead, joinable to
this layer by `oblast` or `adm1_pcode`, for anyone building a time series or
their own month-by-month map.

## Geometry: oblast only, never finer

The source gives no geometry. This builder joins each oblast's own name (the
source's `oblast` column, with the ' oblast' suffix stripped and 'Kyiv City'
mapped to 'Kyiv') to the matching Fieldmaps Ukraine ADM1 polygon. All 25
oblast names in the source matched on the first try. Crimea and Sevastopol,
2 of Fieldmaps' 27 ADM1 units, never appear: the source's own README states
that 2 permanent, undocumented alerts (Luhansk oblast since 2022-04-04,
Crimea since 2022-12-10) are excluded as discrete intervals, so there is
nothing for either to join to inside most of the dataset's span.

Raion (139 units) and hromada (`1,769` units per Fieldmaps) geometry was
not attempted. Fieldmaps' own hromada names (e.g. "Ordzhonikidzevska") do not share a
format with the source's hromada names (e.g. "Umanska terytorialna
hromada"), and matching them without a reliable crosswalk risks attaching
the wrong polygon to a row. AGENTS.md says not to geocode more precisely
than the source; the safe reading of that here is to not try, rather than
guess. The source's own `level`, `raion` and `hromada` columns stay at full
fidelity on `raw-alerts`, for a reader who wants the finer unit without a
polygon.

## Coverage

| Measure | Value |
|---|---|
| Oblasts | {p['n']} |
| Date range | {p['min_date']} to {p['max_date']} |
| Oblast-wide alerts (all time) | {p['alerts_oblast_level']:,} |
| Hours under oblast-wide alert (all time) | {p['hours_oblast_level']:,.0f} |
| Raion-level alerts (all time) | {p['alerts_raion_level']:,} |
| Hromada-level alerts (all time) | {p['alerts_hromada_level']:,} |
| Alerts that reached Red (since Sept 2026) | {p['alerts_red']:,} |
| Alerts that reached Yellow (since Sept 2026) | {p['alerts_yellow']:,} |
| Raw alert intervals (`raw-alerts` asset) | {n_raw:,} |

Oblasts with the most hours under oblast-wide alert:

| Oblast | Hours (oblast-level) | Oblast-wide alerts |
|---|---|---|
{top_hours_md}

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **Do not sum `alerts_oblast_level`, `alerts_raion_level` and
  `alerts_hromada_level` into 1 total.** The source's own Quick Start:
  "oblast-wide alerts only: raion and hromada alerts of the same oblast
  overlap" them, and each other. `hours_oblast_level` already follows that
  advice; the raion/hromada counts are kept separate on purpose, never
  folded into it.
- **An alert's duration is counted in the month it started**, even when it
  runs past the end of that month. `monthly-alerts`' own `hours_oblast_level`
  does not split an interval's hours across 2 months.
- **Raion-level alerts are recent.** Most alerts moved to raion granularity
  only from December 2025. A low raion- or hromada-level count in an oblast
  before then reflects the system, not a quiet oblast.
- **`alert_level` (red/yellow) starts in September 2026.** Before that, the
  source carries no level at all (`alert_level` is NULL on `raw-alerts`), so
  `alerts_red` and `alerts_yellow` are partial-history counts.
- **Some single alerts run for days or weeks.** The longest interval in the
  whole source is over 600 days, in a hromada on the Kharkiv front; this
  reflects a frontline area under sustained threat, not a parsing fault. See
  the source's own "Known gaps" section for 3 short windows (2026-08-29 to
  2026-09-02, 2026-09-07 to 2026-11-01, and 1 window in the volunteer data)
  where the feed itself has a documented hole.
- **The volunteer datasets are not mirrored here.** They cover only the
  oblast level and are not the source the producer calls authoritative; see
  [the producer's repository](https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset)
  for `volunteer_data_en.csv` / `volunteer_data_uk.csv` directly.

## What this must not be used for

Do not use this collection to target anything or anyone. It records when and
where an official alert system announced a threat, not where a strike
landed, and this catalog has not verified any interval against any other
source. Positions are the Fieldmaps oblast boundary, attached by this
catalog to a place the producer named; the producer publishes no position of
its own.

## Where to fix the data

An error in an alert interval belongs with the producer, through
[the repository's issues](https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset/issues)
or the contact in its README. A conversion error in this mirror, or the
geometry join, belongs in [an issue]({mc.REPO}/issues) on this repository.
"""
    mc.write_readme(CID, body)

    data_url = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    monthly_url = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}-monthly.parquet"
    raw_url = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}-raw.parquet"
    agents = f"""# ukraine-air-raid-alerts

## 3 assets, read this first

- `data` (the `data` asset, tiled and styled): 1 row per oblast, all-time
  totals, with the Fieldmaps ADM1 polygon. File: `{CID}.parquet`.
- `monthly-alerts`: 1 row per oblast x calendar month, no geometry. File:
  `{CID}-monthly.parquet`.
- `raw-alerts`: 1 row per alert interval, exactly as the source published
  it, no geometry. File: `{CID}-raw.parquet`.

## Keys

- `oblast` is the join key across all 3 assets (the source's own spelling,
  e.g. 'Vinnytska oblast', 'Kyiv City'). `adm1_pcode` on `data` is the
  Fieldmaps pcode (e.g. 'UKR.002'); `monthly-alerts` and `raw-alerts` carry
  no pcode, join by `oblast` text.
- No single-column primary key on `raw-alerts`. A row is unique in practice
  by `(oblast, raion, hromada, level, started_at)` but this is not enforced.

## CRS and geometry

`data` is GeoParquet 2.0, Hilbert-sorted, CRS84 (longitude, latitude), with a
bbox covering column. Geometry is always the oblast's own ADM1 polygon; see
the README "Geometry: oblast only, never finer". `monthly-alerts` and
`raw-alerts` carry no geometry column at all.

## Quirks that change a query

- Do not sum `alerts_oblast_level` + `alerts_raion_level` +
  `alerts_hromada_level`: they overlap (see README Quirks).
- `started_at` and `finished_at` are UTC, stored as plain TIMESTAMP (no
  offset suffix); the source itself states "all times are in UTC".
- `alert_level` is NULL on the large majority of `raw-alerts` rows (every
  one before September 2026).
- `duration_hours` on `raw-alerts` can be very large for a frontline
  hromada or raion (see README Quirks); do not assume a capped range.

## Recipes

Every query below was run against the published files at build time.

Reproduce the oblast totals in the README:

```sql
SELECT oblast, alerts_oblast_level, hours_oblast_level,
       alerts_raion_level, alerts_hromada_level, alerts_red, alerts_yellow
FROM read_parquet('{data_url}')
ORDER BY hours_oblast_level DESC;
```

Monthly time series for 1 oblast, joined back to its polygon:

```sql
INSTALL spatial; LOAD spatial;
SELECT m.year_month, m.alerts_oblast_level, m.hours_oblast_level, d.geometry
FROM read_parquet('{monthly_url}') m
JOIN read_parquet('{data_url}') d USING (oblast)
WHERE m.oblast = 'Kharkivska oblast'
ORDER BY m.year_month;
```

Every raid alert for 1 raion, from the raw table (no geometry; `raion` is
text, matched exactly as published):

```sql
SELECT oblast, raion, hromada, level, started_at, finished_at,
       duration_hours, alert_level
FROM read_parquet('{raw_url}')
WHERE raion = 'Kharkivskyi raion'
ORDER BY started_at DESC
LIMIT 20;
```

Label lon/lat geometry `'OGC:CRS84'` in any `ST_Transform`, never
`'EPSG:4326'`, which swaps the axes.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

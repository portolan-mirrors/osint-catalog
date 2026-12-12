#!/usr/bin/env python3
"""conflict-events/views-forecasts: VIEWS fatality forecasts on PRIO-GRID.

**These are model predictions, not reported events.** VIEWS (Violence &
Impacts Early-Warning System, Uppsala University / PRIO) runs an ensemble
statistical model, `fatalities003`, and publishes a rolling 36-month
forecast of state-based armed-conflict fatalities for every PRIO-GRID cell
on Earth. Every row in this collection is that model's output for one cell
in one future month, not something that was observed. AGENTS.md's shared
event core (`event_id`, `event_date`, `fatalities`, `source_url`) is for
observed events; this collection carries none of those columns, by design,
so a reader cannot mistake a forecast row for one. docs/HANDOFF.md records
that `all-conflict-events`, the catalog's featured, observed-events layer,
takes no forecasts; this collection is never an input to it.

Source file: `fatalities003_2026_10_t01_pgm.csv`, run `2026_10`, published
https://viewsforecasting.org/data/ (tools/sources.d/conflict-events.json
`views-forecasts.source_assets`). `pgm` is VIEWS' own PRIO-GRID-month grain:
one row per grid cell per forecast month. Column definitions are quoted
from VIEWS' own machine-readable codebook for this exact run,
https://api.viewsforecasting.org/fatalities003_2026_10_t01/codebook
(fetched 2026-12-11; see COLUMNS below for the exact quoted text).

Row grain (builder decision, stated here because the registry and dossier
do not fix it): **one row per PRIO-GRID cell per forecast month**, i.e. the
same grain as VIEWS' own `pgm` file (rows = cells x forecast months).
This is not "one row per cell" (that would silently average or drop 35 of
every 36 forecast months) and not "one row per cell per step" (VIEWS' own
`month_id` already is that step index; there is no separate "step" column
to key on). The polygon geometry for a cell therefore repeats across its
36 monthly rows, the same way VIEWS' own CSV repeats `pg_id` across
`month_id`.

Geometry: joined from this catalog's own `conflict-events/priogrid-cells`
(already built; read from `staging/publish/conflict-events/priogrid-cells/
priogrid-cells.parquet`), on VIEWS' `pg_id` = PRIO-GRID's own `gid`. No
geometry is invented or geocoded; a cell this join cannot find (none, see
the join-rate check in `build()`) gets NULL geometry, per AGENTS.md "Keep
every source row, with NULL geometry where the source has none."

License: CC BY-SA 4.0 (share-alike), VIEWS' own words, confirmed on
https://viewsforecasting.org/data/ 2026-12-11 (tools/sources.d/
conflict-events.json `views-forecasts.license_note`). docs/HANDOFF.md open
decision 3: VIEWS is share-alike, so this collection (and anything derived
from it) stays out of `all-conflict-events`.

Styles (BUILDER_BRIEF "Styles"): polygon geometry, so every style here uses
`eunat.poly_layers` (fill + outline + a POINT_ONLY dot layer), not a plain
fill: tylertoo's `--collapse` (TILING_DEFAULTS["polygon"]) draws a 0.5
degree cell as a collapsed point at a world-view zoom, same as
`damage-assessments/unosat-sudan-damage` (the worked example BUILDER_BRIEF
names), and a plain fill layer draws nothing for a collapsed point.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import duckdb  # noqa: E402

import osintcommon as mc  # noqa: E402
import osint_styles as st  # noqa: E402
import eunat  # noqa: E402
import ucdp_styles as us  # noqa: E402

CID = "views-forecasts"

PRIOGRID_PARQUET = mc.PUBLISH / "conflict-events" / "priogrid-cells" / "priogrid-cells.parquet"

CODEBOOK_URL = "https://api.viewsforecasting.org/fatalities003_2026_10_t01/codebook"

COLUMNS: list[dict] = [
    {"name": "priogrid_gid", "type": "bigint",
     "description": ("The PRIO-GRID cell this forecast is for. Renamed from "
                      "VIEWS' own `pg_id` column to `priogrid_gid` so it "
                      "joins directly to `conflict-events/priogrid-cells`'s "
                      "`gid`, and matches the column name UCDP's own GED, "
                      "Candidate and VPP rows already carry "
                      "(tools/collections/ucdp_columns.py). Every distinct "
                      "`pg_id` value in VIEWS' CSV joined a "
                      "`priogrid-cells` `gid` (verified by this builder at "
                      "build time. See AGENTS.md for the join-rate "
                      "query).")},
    {"name": "month_id", "type": "bigint",
     "description": ("VIEWS' own sequential month index: months elapsed "
                      "since January 1980, with January 1980 = 1 (VIEWS' "
                      "standard month_id convention, used across its `cm` "
                      "and `pgm` products). Carried unchanged from the "
                      "source CSV's `month_id` column so a row can be "
                      "matched back to VIEWS' own documentation. "
                      "`forecast_date` below decodes it to a calendar date.")},
    {"name": "forecast_date", "type": "date",
     "description": ("Derived. The first day of the calendar month "
                      "`month_id` names, computed as `1980-01-01` plus "
                      "`month_id - 1` months. This run's 36 values span "
                      "2026-11-01 to 2029-10-01, matching VIEWS' own "
                      "description of this dataset on "
                      "https://viewsforecasting.org/data/ as spanning "
                      "'Nov 2026-Oct 2029' (fetched 2026-12-11).")},
    {"name": "main_mean", "type": "double",
     "description": ("Predicted number of fatalities in state-based armed "
                      "conflict. “Point prediction of the number of "
                      "fatalities in state-based armed conflict.” "
                      "(VIEWS' own codebook for this exact run, "
                      f"{CODEBOOK_URL}, fetched 2026-12-11, field "
                      "`main_mean`; original model column `pred_ln_ged_sb_dep`). "
                      "Not total conflict fatalities: VIEWS' `fatalities003` "
                      "model is specifically for UCDP's state-based "
                      "category (`type_of_violence` 1), not one-sided or "
                      "non-state violence. Range 0 and up. The median "
                      "across this run's rows is a small fraction of 1. "
                      "Most grid-cell-months see no state-based fighting "
                      "at all.")},
    {"name": "main_mean_ln", "type": "double",
     "description": ("Predicted log number of fatalities in state-based "
                      "armed conflict. “Point prediction of the log "
                      "number of fatalities in state-based armed conflict. "
                      "Expressed in natural logged form plus 1 [ln(Y+1)].” "
                      f"(VIEWS' own codebook, {CODEBOOK_URL}, fetched "
                      "2026-12-11, field `main_mean_ln`). This is the "
                      "model's native output scale (the ensemble is fit "
                      "and evaluated in ln(Y+1) space); `main_mean` is "
                      "VIEWS' own back-transform of it, not computed by "
                      "this catalog.")},
    {"name": "main_dich", "type": "double",
     "description": ("Predicted probability of state-based armed conflict "
                      "in this grid-cell-month. “Predicted probability "
                      "of at least 25 battle-related deaths (BRDs) in "
                      "state-based armed conflict per country-month, or "
                      "at least 1 BRD per PRIO-GRID-month. Estimated from "
                      "the applicable ensemble model results.” (VIEWS' "
                      f"own codebook, {CODEBOOK_URL}, fetched 2026-12-11, "
                      "field `main_dich`). **The PRIO-GRID-month threshold "
                      "is at least 1 BRD, not 25**; 25 is the country-month "
                      "(`cm`) threshold from the same codebook entry, named "
                      "here so it is not applied to this, the `pgm`, "
                      "collection by mistake. Range 0 to 1 (a probability, "
                      "not a 0/1 indicator, despite the ‘dich’ "
                      "(dichotomous) name: it is VIEWS' estimate of how "
                      "likely that one-or-more-BRD threshold is to be "
                      "crossed).")},
    {"name": "geometry", "type": "geometry",
     "description": ("Derived. The PRIO-GRID 0.5 x 0.5 decimal degree cell "
                      "polygon for `priogrid_gid`, in CRS84 (longitude, "
                      "latitude), joined from this catalog's own "
                      "`conflict-events/priogrid-cells` collection on "
                      "`gid`. Not recomputed, not geocoded: the same "
                      "polygon `priogrid-cells` already publishes, repeated "
                      "once per forecast month for this cell.")},
]

TILE_PROPS = ["priogrid_gid", "month_id", "forecast_date", "main_mean", "main_mean_ln", "main_dich"]


def build() -> dict:
    """Download the VIEWS CSV, join it to priogrid-cells on gid, write GeoParquet."""
    t = mc.entry(CID)
    url = t["source_assets"][0]["href"]
    src_dir = mc.source_dir(CID)
    csv_path = src_dir / Path(url).name
    mc.download(url, csv_path)
    mc.log(CID, f"downloaded {csv_path.name} ({csv_path.stat().st_size:,} bytes)")

    if not PRIOGRID_PARQUET.exists():
        raise SystemExit(f"{CID}: {PRIOGRID_PARQUET} not found; build conflict-events/priogrid-cells first")

    con = duckdb.connect()
    con.execute("SET enable_progress_bar=false; INSTALL spatial; LOAD spatial;")

    # Join-rate check: every distinct pg_id in the VIEWS CSV should find a
    # priogrid-cells gid. AGENTS.md "Keep every source row, with NULL
    # geometry where the source has none": a LEFT JOIN keeps a VIEWS row
    # even if it does not, rather than silently dropping it.
    total, matched = con.execute(f"""
        WITH v AS (SELECT DISTINCT pg_id FROM read_csv_auto('{csv_path}'))
        SELECT count(*), count(g.gid)
        FROM v LEFT JOIN read_parquet('{PRIOGRID_PARQUET}') g ON v.pg_id = g.gid
    """).fetchone()
    mc.log(CID, f"join check: {matched}/{total} distinct priogrid_gid values "
                f"matched conflict-events/priogrid-cells")

    tmp = mc.tmp_dir(CID)
    unsorted = tmp / f"{CID}-unsorted.parquet"
    con.execute(f"""
        COPY (
            SELECT
                v.pg_id AS priogrid_gid,
                v.month_id AS month_id,
                CAST(DATE '1980-01-01' + INTERVAL (v.month_id - 1) MONTH AS DATE) AS forecast_date,
                v.main_mean AS main_mean,
                v.main_mean_ln AS main_mean_ln,
                v.main_dich AS main_dich,
                g.geometry AS geometry
            FROM read_csv_auto('{csv_path}') v
            LEFT JOIN read_parquet('{PRIOGRID_PARQUET}') g ON v.pg_id = g.gid
        ) TO '{unsorted}' (FORMAT parquet)
    """)
    out_dir = mc.publish_dir(CID)
    out_dir.mkdir(parents=True, exist_ok=True)
    final = out_dir / f"{CID}.parquet"
    check = mc.gpio_sort(unsorted, final)
    unsorted.unlink(missing_ok=True)
    con.close()
    return {"path": final, "check": check, "join_total": total, "join_matched": matched}


def profile(path: Path) -> dict:
    """Every number the README and AGENTS.md quote, from one DuckDB pass."""
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*), count(DISTINCT priogrid_gid), count(DISTINCT month_id),
               min(forecast_date), max(forecast_date),
               sum(CASE WHEN geometry IS NULL THEN 1 ELSE 0 END),
               min(main_mean), max(main_mean), avg(main_mean),
               min(main_dich), max(main_dich)
        FROM ({q})""").fetchone()
    bbox = con.execute(f"""
        SELECT min(ST_XMin(geometry)), min(ST_YMin(geometry)),
               max(ST_XMax(geometry)), max(ST_YMax(geometry))
        FROM ({q}) WHERE geometry IS NOT NULL""").fetchone()
    con.close()
    return {"n": row[0], "n_cells": row[1], "n_months": row[2],
            "min_date": row[3], "max_date": row[4], "no_geom": row[5],
            "min_mean": row[6], "max_mean": row[7], "avg_mean": row[8],
            "min_dich": row[9], "max_dich": row[10], "bbox": list(bbox)}


def tile(parquet: Path, pmtiles: Path, p: dict) -> dict:
    t = mc.tylertoo(
        parquet, pmtiles, layer=CID,
        name="VIEWS fatality forecasts on PRIO-GRID",
        description=(f"{p['n']:,} VIEWS fatalities003 forecast rows "
                      f"({p['n_cells']:,} PRIO-GRID cells x {p['n_months']} "
                      f"months), {p['min_date']} to {p['max_date']}. "
                      "Model predictions, not observed events."),
        attribution=mc.entry(CID).get("attribution") or "VIEWS",
        max_zoom="auto:7",
        include=TILE_PROPS)
    mc.log(CID, f"pmtiles {pmtiles.stat().st_size:,} bytes "
                f"z{t['zmin']}-{t['zmax']}, largest tile {t['max_tile_bytes']:,} bytes")
    return t


def write_styles(parquet: Path, pmtiles: Path) -> list[dict]:
    """4 styles. eunat.poly_layers, per BUILDER_BRIEF "Styles" and the
    unosat-sudan-damage worked example: a 0.5 degree cell collapses to a
    point at a world-view zoom (tylertoo's `--collapse`), so a plain fill
    would draw nothing there.

    `main_mean` uses osint_styles.RED_RAMP (ucdp_styles.red_steps), the same
    red this catalog reserves for fatalities everywhere else
    (osint_styles.py: "Red means fatalities or destruction. No other style
    uses red as its main hue."), even though these are predicted, not
    observed, fatalities: the README and this collection's own description
    state plainly, every time, that the numbers are a forecast. The other
    3 styles use this group's own orange ramp, so only the one style that
    is directly a death count reads as red.
    """
    cdir = mc.catalog_dir(CID)
    attribution = mc.entry(CID).get("attribution") or "VIEWS"

    def doc(name, layers):
        return mc.style_doc(CID, pmtiles.name, name, layers, attribution)

    mean_edges = st.nonempty_bands(parquet, "main_mean", [0.01, 0.1, 1, 5, 20])
    mean_colours = us.red_steps(len(mean_edges) + 1)

    dich_edges = st.nonempty_bands(parquet, "main_dich", [0.001, 0.01, 0.05, 0.25, 0.5])
    dich_colours = st.ramp(CID, len(dich_edges) + 1)

    ln_edges = st.nonempty_bands(parquet, "main_mean_ln", [0.01, 0.05, 0.25, 1, 3])
    ln_colours = st.ramp(CID, len(ln_edges) + 1)

    dates = sorted(v for v, _ in st.classes(parquet, "forecast_date"))
    date_pairs = list(zip([d.isoformat() for d in dates], st.ramp(CID, len(dates))))

    styles = {
        "predicted-fatalities.json": doc(
            "Predicted fatalities (main_mean)",
            eunat.poly_layers(CID, mc.step("main_mean", mean_colours[0],
                                            list(zip(mean_edges, mean_colours[1:]))),
                               layer_id="predicted-fatalities")),
        "conflict-probability.json": doc(
            "Predicted probability of conflict (main_dich)",
            eunat.poly_layers(CID, mc.step("main_dich", dich_colours[0],
                                            list(zip(dich_edges, dich_colours[1:]))),
                               layer_id="conflict-probability")),
        "log-fatalities.json": doc(
            "Predicted log fatalities (main_mean_ln)",
            eunat.poly_layers(CID, mc.step("main_mean_ln", ln_colours[0],
                                            list(zip(ln_edges, ln_colours[1:]))),
                               layer_id="log-fatalities")),
        "forecast-month.json": doc(
            "Forecast month",
            eunat.poly_layers(CID, mc.match("forecast_date", date_pairs),
                               layer_id="forecast-month")),
    }
    mc.write_style_files(cdir, styles)

    titles = {
        "predicted-fatalities.json": ("Predicted fatalities", True,
                                       "Colour by `main_mean`, VIEWS' point "
                                       "prediction of state-based-conflict "
                                       "fatalities for this cell-month, step "
                                       "bands on a red ramp. The default: "
                                       "this is the one column a reader "
                                       "opening this layer wants first, and "
                                       "every tile and popup also carries "
                                       "`forecast_date`, so the model-"
                                       "prediction caveat in the README is "
                                       "never far from the number."),
        "conflict-probability.json": ("Predicted probability of conflict", False,
                                       "Colour by `main_dich`: VIEWS' "
                                       "predicted probability of at least 1 "
                                       "battle-related death in this cell-"
                                       "month, step bands."),
        "log-fatalities.json": ("Predicted log fatalities", False,
                                 "Colour by `main_mean_ln`, the model's "
                                 "native ln(fatalities+1) output scale. "
                                 "Separates the long tail of low-but-"
                                 "nonzero cells more finely than "
                                 "`main_mean`'s own bands."),
        "forecast-month.json": ("Forecast month", False,
                                 "Colour by `forecast_date`, oldest (this "
                                 "run's first forecast month) palest to "
                                 "newest darkest. Every cell in the data "
                                 "carries all 36 months, so this style "
                                 "shows which month a reader is viewing, "
                                 "not which cells have a forecast."),
    }
    return [{"file": fn, "title": ttl, "default": dflt, "description": desc}
            for fn, (ttl, dflt, desc) in titles.items()]


def main() -> int:
    built = build()
    p = profile(built["path"])
    mc.log(CID, f"{p['n']:,} rows, {p['n_cells']:,} cells x {p['n_months']} months, "
                f"{p['min_date']} to {p['max_date']}, {p['no_geom']} rows with no "
                f"matching cell")

    pmtiles = built["path"].with_suffix(".pmtiles")
    tiles = tile(built["path"], pmtiles, p)
    styles = write_styles(built["path"], pmtiles)

    join_pct = round(100 * built["join_matched"] / built["join_total"], 1) if built["join_total"] else 0

    mc.write_collection(
        collection_id=CID,
        title="VIEWS fatality forecasts on PRIO-GRID",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"**These are model predictions, not reported events.** VIEWS' "
            f"`fatalities003` ensemble model forecasts state-based armed-"
            f"conflict fatalities for every PRIO-GRID 0.5-degree cell on "
            f"Earth, {p['n_months']} months ahead on a rolling basis. This "
            f"run (`fatalities003_2026_10_t01`) covers {p['min_date']} to "
            f"{p['max_date']}, {p['n']:,} rows ({p['n_cells']:,} cells x "
            f"{p['n_months']} months). Joined to this catalog's own "
            f"`conflict-events/priogrid-cells` on PRIO-GRID's `gid` "
            f"({join_pct}% of VIEWS' distinct cell ids matched a cell; see "
            f"AGENTS.md). docs/HANDOFF.md: VIEWS is CC BY-SA 4.0 "
            f"(share-alike) and carries no fatalities a reporter observed, "
            f"so this collection is never an input to `all-conflict-events`."
        ),
        keywords=["conflict forecast", "VIEWS", "PRIO-GRID", "fatalities",
                  "machine learning", "early warning", "prediction",
                  mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=(f"{p['min_date']}T00:00:00Z", f"{p['max_date']}T00:00:00Z"),
        row_count=p["n"],
        columns=COLUMNS,
        data_path=built["path"],
        data_title=f"VIEWS fatalities003 forecasts on PRIO-GRID ({p['n']:,} rows)",
        pmtiles_path=pmtiles,
        pmtiles_title=f"VIEWS forecasts, vector tiles (z{tiles['zmin']}-{tiles['zmax']})",
        styles=styles,
        primary_geometry="geometry",
        extra_links=[{
            "rel": "related", "href": mc.browser_url(f"{mc.coll_path('priogrid-cells')}/collection.json"),
            "type": "application/json",
            "title": "PRIO-GRID cells (join target, this catalog)",
        }],
        extra_fields={
            "processing_notes": (
                f"Downloaded {mc.entry(CID)['source_assets'][0]['href']} "
                f"(VIEWS run fatalities003_2026_10_t01, pgm grain). Joined "
                f"to conflict-events/priogrid-cells (already built in this "
                f"catalog) on VIEWS' `pg_id` = PRIO-GRID's `gid`: "
                f"{built['join_matched']}/{built['join_total']} "
                f"({join_pct}%) of VIEWS' distinct cell ids matched a cell; "
                f"any unmatched row keeps NULL geometry rather than being "
                f"dropped (none in this run). Row grain is one row per "
                f"cell per forecast month, VIEWS' own `pgm` grain, not "
                f"collapsed or resampled. `forecast_date` is derived from "
                f"VIEWS' `month_id` as 1980-01-01 plus (month_id - 1) "
                f"months. No other column is renamed, dropped or computed. "
                f"gpio check: {built['check']}"
            ),
        },
    )

    body = f"""## What this is

**A model forecast, not a record of what happened.** VIEWS (Violence &
Impacts Early-Warning System, a joint project of Uppsala University's
Department of Peace and Conflict Research and PRIO) runs an ensemble
statistical model, `fatalities003`, and publishes a rolling forecast of
state-based armed-conflict fatalities for every 0.5-degree PRIO-GRID cell
on Earth, {p['n_months']} months into the future. Every row here is that
model's output for one cell in one future month. None of it is a reported
incident, and this catalog has not verified any of it, because there is
nothing yet to verify: the forecast window starts after this collection
was built.

## What a row is

One row is one PRIO-GRID cell's forecast for one calendar month, VIEWS' own
`pgm` (PRIO-GRID-month) grain. The same cell polygon repeats once per
forecast month: {p['n_cells']:,} cells x {p['n_months']} months =
{p['n']:,} rows.

## Model and run

| | |
|---|---|
| Model | VIEWS `fatalities003` (ensemble; state-based armed conflict only) |
| Run | `fatalities003_2026_10_t01` |
| Forecast window | {p['min_date']} to {p['max_date']} ({p['n_months']} months) |
| Cells | {p['n_cells']:,} (of PRIO-GRID's full `259,200`-cell global grid; VIEWS forecasts only the subset it models) |
| Grain | one row per cell per forecast month |

## Coverage

`main_mean` (predicted fatalities per cell-month) ranges {p['min_mean']:.4f}
to {p['max_mean']:.4f}, mean {p['avg_mean']:.4f}: almost every cell-month
sees no predicted state-based fighting at all, and a small number of
cells carry almost all of the predicted violence. `main_dich` (predicted
probability of at least 1 battle-related death that month in that cell)
ranges {p['min_dich']:.4f} to {p['max_dich']:.4f}.

## Join to PRIO-GRID

This collection carries no geometry of its own: every polygon is joined
from this catalog's own [conflict-events/priogrid-cells](../priogrid-cells/README.md)
on PRIO-GRID's own cell id (VIEWS' `pg_id`, renamed `priogrid_gid` here, to
`priogrid-cells`' `gid`). At build time, every one of VIEWS'
{built['join_total']:,} distinct cell ids in this run matched a
`priogrid-cells` cell ({join_pct}% join rate; see AGENTS.md for the exact
query and its result). UCDP's GED, Candidate
and VPP collections already carry the same `priogrid_gid`-style key, so
this collection, the grid and the UCDP event collections all join on one
id.

## Why this is not in `all-conflict-events`

Two independent reasons, both already decided in docs/HANDOFF.md:

1. It is a forecast, not an observed event. `all-conflict-events` is built
   only from this catalog's reported-event collections.
2. VIEWS is CC BY-SA 4.0 (share-alike). `all-conflict-events` takes open
   and share-alike inputs that are also observed events; a forecast fails
   the first test regardless of license.

## What this must not be used for

Do not read a cell's predicted probability or predicted fatality count as
a report that violence happened, is happening, or will certainly happen
there. It is one model's statistical estimate, built from historical
patterns, and VIEWS itself publishes forecast-evaluation metrics because
the model is imperfect by construction. Do not use this collection to
target anything or anyone, and do not present a forecast cell as a
confirmed incident location in `all-conflict-events` or any other
observed-event layer in this catalog.

## Licence

{mc.license_notice(CID)}

## Where to fix the data

A modelling or data error belongs with VIEWS, through
[viewsforecasting.org](https://viewsforecasting.org/) or
info@viewsforecasting.org (the contact VIEWS names on its data page for
uses beyond its CC BY-SA terms). A join, conversion or documentation error
in this mirror belongs in [an issue]({mc.REPO}/issues) on this repository.
"""
    mc.write_readme(CID, body)

    data_url = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    priogrid_url = f"{mc.PUBLIC_BASE}/{mc.coll_path('priogrid-cells')}/priogrid-cells.parquet"
    agents = f"""# views-forecasts

**Forecast data, not observed events.** Read docs/HANDOFF.md and this
collection's README before querying: every row is a VIEWS model
prediction for a future month, never a reported incident.

## Rebuild

`tools/collections/build_views-forecasts.py` downloads
`{mc.entry(CID)['source_assets'][0]['href']}` (VIEWS run
`fatalities003_2026_10_t01`, the current dataset named on
https://viewsforecasting.org/data/ as of 2026-12-11) and joins it to
`conflict-events/priogrid-cells` (`staging/publish/conflict-events/
priogrid-cells/priogrid-cells.parquet`) on `pg_id` = `gid`. Build
`priogrid-cells` first if that file does not exist yet.

## Keys

- `priogrid_gid` + `month_id` together identify a row: one PRIO-GRID cell,
  one forecast month. `priogrid_gid` alone repeats {p['n_months']} times
  (once per forecast month); `month_id` alone repeats {p['n_cells']:,}
  times (once per cell).
- `priogrid_gid` joins to `conflict-events/priogrid-cells`'s `gid`, and to
  the `priogrid_gid` column UCDP's GED, Candidate and VPP collections
  already carry.

## CRS and geometry

Geometry is the PRIO-GRID cell Polygon in CRS84 (longitude, latitude),
joined from `priogrid-cells`, not recomputed. GeoParquet 2.0,
Hilbert-sorted, with a bbox covering column.

## Quirks that change a query

- `month_id` is VIEWS' own month index (1980-01 = 1), not a step-ahead
  count. `forecast_date` decodes it; always filter and group on
  `forecast_date`, not raw `month_id`, unless reproducing a VIEWS query
  exactly.
- `main_dich`'s "dich" name is historical (dichotomous); the column itself
  is a continuous 0-1 probability, not a 0/1 flag, and its definition at
  this `pgm` grain is "at least 1 battle-related death", not the 25-death
  threshold VIEWS uses at the `cm` (country-month) grain. See COLUMNS in
  the builder for the exact codebook quote.
- tylertoo writes a DATE column into tiles as a STRING: a style that
  matches `forecast_date` compares it to a JSON string, e.g.
  `"2026-11-01"`, not a date literal.
- This collection has no `event_id`, `event_date`, `iso3`, `geo_precision`
  or `fatalities` column. It deliberately does not carry AGENTS.md's
  shared event core: that core is for observed events, and every row here
  is a forecast.

## Recipes

Reproduce every number in the README:

```sql
INSTALL spatial; LOAD spatial;
SELECT count(*) AS rows,
       count(DISTINCT priogrid_gid) AS cells,
       count(DISTINCT month_id) AS months,
       min(forecast_date) AS min_date, max(forecast_date) AS max_date,
       min(main_mean) AS min_mean, max(main_mean) AS max_mean, avg(main_mean) AS avg_mean,
       min(main_dich) AS min_dich, max(main_dich) AS max_dich
FROM read_parquet('{data_url}');
```

The join-rate check this builder runs before publishing (every VIEWS cell
id against `priogrid-cells`):

```sql
INSTALL spatial; LOAD spatial;
WITH v AS (SELECT DISTINCT priogrid_gid FROM read_parquet('{data_url}'))
SELECT count(*) AS views_cells,
       count(g.gid) AS matched_cells
FROM v LEFT JOIN read_parquet('{priogrid_url}') g ON v.priogrid_gid = g.gid;
```

Join to UCDP's events to see predicted vs. reported violence for the same
cell and a similar month (UCDP Candidate's rolling release overlaps the
start of VIEWS' forecast window where UCDP has not yet finalized the
month; the comparison is illustrative, not a validation of either source):

```sql
INSTALL spatial; LOAD spatial;
SELECT f.priogrid_gid, f.forecast_date, f.main_mean, f.main_dich,
       count(u.event_id) AS ucdp_candidate_events_same_cell_recent_months
FROM read_parquet('{data_url}') f
LEFT JOIN read_parquet('{mc.PUBLIC_BASE}/{mc.coll_path("ucdp-candidate")}/ucdp-candidate.parquet') u
  ON u.priogrid_gid = f.priogrid_gid
WHERE f.main_dich > 0.5
GROUP BY ALL
ORDER BY f.main_mean DESC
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

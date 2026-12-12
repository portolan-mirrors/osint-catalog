#!/usr/bin/env python3
"""reference/ref-overture: Overture Maps divisions (place names and centroids).

No data here (AGENTS.md "Three collection modes", mode `reference`). This
collection points at Overture Maps' `divisions` theme, already published as
a Portolan catalog (https://nlebovits.github.io/overture-portolan/catalog.json),
and gives a tested DuckDB recipe that finds the nearest named Ukrainian
oblast for every `conflict-events/ucdp-ged` event, using Overture's
`division` (point) dataset read straight from Overture's own release bucket.

`building`, the dataset that would answer "which buildings sit under a
UNOSAT damage point", is not used by the tested recipe: see the "Why
divisions, not buildings" note in the README and AGENTS.md for the timed
tests that ruled it out.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import duckdb  # noqa: E402

import osintcommon as mc  # noqa: E402
import ref_common as rc  # noqa: E402

CID = "ref-overture"
UPSTREAM_COLLECTION = "https://nlebovits.github.io/overture-portolan/divisions/division/collection.json"
UPSTREAM_DATA = ("https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/release/"
                 "2026-11-18.0/theme=divisions/type=division/"
                 "part-00000-042a5a03-8f91-5458-896a-b4ace19097d9-c000.zstd.parquet")
UKR_BBOX = [22.0, 44.3, 40.3, 52.5]


def run_recipe() -> dict:
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs; SET geometry_always_xy = true;")
    ged = mc.publish_dir("ucdp-ged") / "ucdp-ged.parquet"
    t0 = time.monotonic()
    rows = con.execute(f"""
        WITH oblasts AS (
            SELECT names.primary AS oblast_name, population, geometry AS centroid
            FROM read_parquet('{UPSTREAM_DATA}')
            WHERE country = 'UA' AND admin_level = 1 AND subtype = 'region'
        ), events AS (
            SELECT event_id, best, geometry
            FROM read_parquet('{ged}')
            WHERE country = 'Ukraine'
              AND longitude BETWEEN {UKR_BBOX[0]} AND {UKR_BBOX[2]}
              AND latitude BETWEEN {UKR_BBOX[1]} AND {UKR_BBOX[3]}
        ), ranked AS (
            SELECT e.event_id, e.best, o.oblast_name, o.population,
                   row_number() OVER (
                       PARTITION BY e.event_id
                       ORDER BY ST_Distance_Sphere(e.geometry, o.centroid)
                   ) AS rn
            FROM events e, oblasts o
        )
        SELECT oblast_name, any_value(population) AS population,
               count(*) AS events, sum(best) AS deaths
        FROM ranked WHERE rn = 1
        GROUP BY 1 ORDER BY 3 DESC LIMIT 10
    """).fetchall()
    elapsed = time.monotonic() - t0
    n_oblasts = con.execute(f"""
        SELECT count(*) FROM read_parquet('{UPSTREAM_DATA}')
        WHERE country = 'UA' AND admin_level = 1 AND subtype = 'region'
    """).fetchone()[0]
    con.close()
    return {"rows": rows, "elapsed": elapsed, "n_oblasts": n_oblasts}


def main() -> int:
    p = run_recipe()
    mc.log(CID, f"recipe ran in {p['elapsed']:.1f}s, matched to {p['n_oblasts']} oblast points")

    top_md = "\n".join(
        f"| {name} | {pop:,.0f} | {events:,} | {deaths:,} |" if pop else
        f"| {name} | n/a | {events:,} | {deaths:,} |"
        for name, pop, events, deaths in p["rows"])

    mc.write_collection(
        collection_id=CID,
        title="Reference: Overture Maps divisions (place names and centroids)",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"No data is mirrored here. This collection points at Overture "
            f"Maps' `divisions` theme, already published as a Portolan "
            f"catalog at [{UPSTREAM_COLLECTION}]({UPSTREAM_COLLECTION}), and "
            f"documents a tested DuckDB recipe that finds, for every "
            f"`conflict-events/ucdp-ged` event in Ukraine, the nearest of "
            f"{p['n_oblasts']} named Ukrainian oblast points. This is a "
            f"nearest-point approximation, not a point-in-polygon match: see "
            f"'Why divisions, not buildings' below for why. The recipe ran "
            f"in {p['elapsed']:.1f} seconds against the live upstream file."
        ),
        keywords=["reference", "place names", "Overture Maps", "divisions",
                  "Ukraine", mc.license_keyword(CID)],
        bbox=UKR_BBOX,
        temporal=(mc.now_iso(), None),
        row_count=None,
        columns=[],
        data_path=None,
        data_title=None,
        pmtiles_path=None,
        pmtiles_title=None,
        styles=[],
        primary_geometry=None,
        extra_links=[
            rc.related_link(UPSTREAM_COLLECTION,
                            "Overture Maps: divisions (upstream Portolan collection)"),
        ],
    )

    body = f"""## What this points at

The [Overture mirror](https://nlebovits.github.io/overture-portolan/catalog.json)
republishes Overture Maps' global buildings, transportation, places,
addresses, divisions and base layers. This collection carries no data of
its own: it names the [`divisions/division`]({UPSTREAM_COLLECTION})
dataset, place points with a name, an admin level and (for many rows) a
population.

## Why divisions, not buildings

Registry-reuse.md's original pairing idea for Overture was "buildings
under a damage point". That turned out not to be a dataset this
collection's recipe could read quickly:

- Overture's raw `building` release has 512 part files globally, no bbox
  covering column and no spatial index. A plain attribute-free glob count
  across all 512 files, prefiltered only by a bbox struct, was still
  running after an estimated 7 minutes and was killed (tested 2026-12-11).
- `division_area` (the polygon version of this collection, administrative
  *boundaries* rather than points) has only 8 part files, but its polygons
  are extremely detailed (`10,000`+ vertices for a single Ukrainian
  oblast, measured on Overture's data, 2026-12-11).
  Fetching all 27 Ukrainian oblast polygons and joining them to UCDP events
  by `ST_Within` took 95-191 seconds across repeated tests, win or lose on
  how many polygons or points were involved; even one polygon against 500
  points took over two minutes.
- `division` (this collection's choice) is one single part file, holds
  simple points instead of polygons, and the same join (nearest named
  place, not polygon containment) runs in under 10 seconds.

The trade-off: a point join finds the *nearest* named place, not the place
whose polygon actually contains the event. Near an oblast border, the
nearest centroid is not always the containing oblast. Treat the oblast name
below as a label, not a certified containment result; `reference/
ref-fieldmaps-admin` gives the polygon-accurate version of this same join
for Ukraine ADM1, at a comparable (about 5 second) runtime, because
FieldMaps' per-country ADM1 file is far smaller and far less detailed than
Overture's global release.

## What the recipe found

Nearest-point join from every `conflict-events/ucdp-ged` Ukraine event to
one of {p['n_oblasts']} named oblast points, in {p['elapsed']:.1f} seconds:

| Oblast (nearest point) | Population | Events | Deaths (`best`) |
|---|---|---|---|
{top_md}

## What this must not be used for

This collection carries no incident data of its own. The join above uses
`conflict-events/ucdp-ged`, whose own README states its use restrictions;
a nearest-named-place label is not a verified administrative assignment.
"""
    rc.write_reference_readme(CID, body)

    ged_url = f"{mc.coll_url('ucdp-ged')}/ucdp-ged.parquet"
    agents = f"""# ref-overture

## What this collection carries

Nothing. `mc.has_data("{CID}")` is `False`: this collection's `mode` is
`reference`. The `upstream-data` asset names one specific part file of
Overture's own `divisions`/`division` release; this catalog hosts no copy
of it.

## The upstream collection

[Overture Maps: divisions]({UPSTREAM_COLLECTION}) (ODbL-1.0). `division` is
points: one row per named place (country, region, county, locality,
neighbourhood...), with `names.primary`, `country` (ISO2), `admin_level`,
`subtype`, `population` (present for many but not all rows) and `geometry`.
Country-level region rows (Ukrainian oblasts) have `admin_level = 1` and
`subtype = 'region'`.

## Why not `building` or `division_area`

Tested 2026-12-11, in order of what this builder tried first:

1. `building` (polygons, 512 global part files, no bbox covering column):
   a bbox-struct-prefiltered `count(*)` glob across all 512 files was
   still running after an estimated 7 minutes and was stopped.
2. `division_area` (polygons, 8 global part files, `country`/`admin_level`/
   `class` columns): filtering to Ukraine's 27 `admin_level=1` polygons and
   joining to ucdp-ged by `ST_Within` took 95-191 seconds across repeated
   runs. Fetching just those 27 polygons without any join, selecting only
   `names.primary` and vertex count, took about 30 seconds on its own;
   several of them have `10,000` to `24,000` vertices.
3. `division` (points, **one** global part file, `population` column
   included): the nearest-point join below runs in under 10 seconds.

If a future task needs true point-in-polygon containment against Overture
(not a nearest-point approximation), expect it to cost at least the
95-191 seconds measured for `division_area`, and budget accordingly: do
not assume the fast path this collection uses generalises to polygons.

## Recipe

Tested against the live upstream file and this catalog's own published
`ucdp-ged`. The coordinate-range prefilter on `events` runs before any
spatial function, per the catalog's performance rule.

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SET geometry_always_xy = true;

WITH oblasts AS (
    SELECT names.primary AS oblast_name, population, geometry AS centroid
    FROM read_parquet('{UPSTREAM_DATA}')
    WHERE country = 'UA' AND admin_level = 1 AND subtype = 'region'
), events AS (
    SELECT event_id, best, geometry
    FROM read_parquet('{ged_url}')
    WHERE country = 'Ukraine'
      AND longitude BETWEEN {UKR_BBOX[0]} AND {UKR_BBOX[2]}
      AND latitude BETWEEN {UKR_BBOX[1]} AND {UKR_BBOX[3]}
), ranked AS (
    SELECT e.event_id, e.best, o.oblast_name, o.population,
           row_number() OVER (
               PARTITION BY e.event_id
               ORDER BY ST_Distance_Sphere(e.geometry, o.centroid)
           ) AS rn
    FROM events e, oblasts o
)
SELECT oblast_name, any_value(population) AS population,
       count(*) AS events, sum(best) AS deaths
FROM ranked WHERE rn = 1
GROUP BY 1 ORDER BY 3 DESC LIMIT 20;
```

## Quirks that change a query

- This is nearest-point, not point-in-polygon. Near a border, the result
  can differ from the oblast a reader would draw on a map. Use
  `reference/ref-fieldmaps-admin` instead when polygon-accurate
  containment matters.
- `country` on `division` rows is an ISO2 code (`'UA'`), not the English
  name `ucdp-ged.country` uses (`'Ukraine'`); do not join on `country`
  directly across the two tables.
- Not every `division` row has a `population` value; `any_value()` above
  returns `NULL` when none of the (here, exactly one) matched rows has one.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md (reference, no data)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

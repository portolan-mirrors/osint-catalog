#!/usr/bin/env python3
"""reference/ref-fieldmaps-admin: FieldMaps Ukraine (UKR) ADM1 boundaries.

No data here (AGENTS.md "Three collection modes", mode `reference`). This
collection points at FieldMaps' edge-matched Ukraine subnational boundaries,
already published as a Portolan catalog
(https://data.source.coop/fieldmaps/subnational/catalog.json), and gives a
tested DuckDB recipe that joins its ADM1 (oblast) polygons to this catalog's
own `conflict-events/ucdp-ged` collection.

The global `global/adm1-polygons` collection covers every country in one
883 MB file with no country-level row-group pruning: a point-in-polygon join
against it, filtered to Ukraine, took 95 seconds in testing. The per-country
file at `iso3/ukr` (4.4 MB) runs the same join in about 4 seconds, so that is
the file this builder's recipe, and its `upstream_data` asset, actually read.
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

CID = "ref-fieldmaps-admin"
UPSTREAM_COLLECTION = "https://data.source.coop/fieldmaps/subnational/iso3/ukr/collection.json"
UPSTREAM_DATA = "https://data.source.coop/fieldmaps/subnational/iso3/ukr/adm1_polygons.parquet"
UKR_BBOX = [22.0, 44.3, 40.3, 52.5]


def run_recipe() -> dict:
    """The tested recipe, run live against both files, for real numbers."""
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;")
    ged = mc.publish_dir("ucdp-ged") / "ucdp-ged.parquet"
    t0 = time.monotonic()
    rows = con.execute(f"""
        WITH oblasts AS (
            SELECT adm1_name, adm1_pcode, geometry
            FROM read_parquet('{UPSTREAM_DATA}')
        ), events AS (
            SELECT event_id, best, geometry
            FROM read_parquet('{ged}')
            WHERE country = 'Ukraine'
              AND longitude BETWEEN {UKR_BBOX[0]} AND {UKR_BBOX[2]}
              AND latitude BETWEEN {UKR_BBOX[1]} AND {UKR_BBOX[3]}
        )
        SELECT o.adm1_name, o.adm1_pcode, count(*) AS events, sum(e.best) AS deaths
        FROM events e JOIN oblasts o ON ST_Within(e.geometry, o.geometry)
        GROUP BY 1, 2 ORDER BY 3 DESC
    """).fetchall()
    elapsed = time.monotonic() - t0
    n_oblasts = con.execute(f"SELECT count(*) FROM read_parquet('{UPSTREAM_DATA}')").fetchone()[0]
    con.close()
    return {"rows": rows, "elapsed": elapsed, "n_oblasts": n_oblasts}


def main() -> int:
    p = run_recipe()
    mc.log(CID, f"recipe ran in {p['elapsed']:.1f}s, {len(p['rows'])} oblasts matched "
                f"out of {p['n_oblasts']} total")

    top = p["rows"][:10]
    top_md = "\n".join(f"| {name} ({code}) | {n:,} | {deaths:,} |" for name, code, n, deaths in top)

    mc.write_collection(
        collection_id=CID,
        title="Reference: FieldMaps Ukraine (UKR) admin boundaries (ADM1)",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"No data is mirrored here. This collection points at "
            f"[FieldMaps]({mc.entry(CID)['providers'][0]['url']})'s edge-matched Ukraine "
            f"subnational boundaries, already published as a Portolan catalog at "
            f"[{UPSTREAM_COLLECTION}]({UPSTREAM_COLLECTION}), and documents a tested "
            f"DuckDB recipe that joins its {p['n_oblasts']} ADM1 (oblast) polygons to "
            f"this catalog's own `conflict-events/ucdp-ged` collection, giving every "
            f"Ukrainian conflict event an oblast name. The recipe ran in "
            f"{p['elapsed']:.1f} seconds against the live upstream file."
        ),
        keywords=["reference", "admin boundaries", "ADM1", "Ukraine", "FieldMaps",
                  "OCHA COD-AB", mc.license_keyword(CID)],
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
                            "FieldMaps: Ukraine (UKR) edge-matched admin boundaries "
                            "(upstream Portolan collection)"),
        ],
    )

    body = f"""## What this points at

FieldMaps publishes edge-matched subnational administrative boundaries for
every country, built from OCHA's Common Operational Datasets (COD-AB), as a
Portolan catalog at
[data.source.coop/fieldmaps/subnational]({UPSTREAM_COLLECTION}). This
collection carries no data of its own: it names the one collection this
catalog's own recipes actually read, [`iso3/ukr`]({UPSTREAM_COLLECTION}), and
gives a tested join to `conflict-events/ucdp-ged`.

## Why the per-country file, not the global one

The global `global/adm1-polygons` collection covers every country in one
883 MB GeoParquet file, with no column that lets DuckDB skip rows by
country before decoding geometry. A point-in-polygon join against it,
filtered to Ukraine, took 95 seconds in testing. The per-country file at
`iso3/ukr` (4.4 MB: just Ukraine's own ADM1 through ADM4 polygons, lines and
points) runs the identical join in about 4 seconds, so that is the file
named in this collection's `upstream-data` asset and read by the recipe
below.

## What the recipe found

Joining {p['n_oblasts']} Ukrainian oblast polygons to every
`conflict-events/ucdp-ged` event inside Ukraine's bounding box, by
`ST_Within`, in {p['elapsed']:.1f} seconds:

| Oblast | Events | Deaths (`best`) |
|---|---|---|
{top_md}

Every number above comes from running the recipe below at build time, not
from a hand-typed count.

## What this must not be used for

This collection carries no incident data of its own. The join above uses
`conflict-events/ucdp-ged`, whose own README states its use restrictions;
this reference adds only an oblast name, not a new claim about any event.
"""
    rc.write_reference_readme(CID, body)

    ged_url = f"{mc.coll_url('ucdp-ged')}/ucdp-ged.parquet"
    agents = f"""# ref-fieldmaps-admin

## What this collection carries

Nothing. `mc.has_data("{CID}")` is `False`: this collection's `mode` is
`reference` in tools/sources.d/reference.json. The `upstream-data` asset on
`collection.json` names FieldMaps' own file; this catalog hosts no copy of
it.

## The upstream collection

[FieldMaps: Ukraine (UKR) edge-matched admin boundaries]({UPSTREAM_COLLECTION}),
part of the [FieldMaps subnational catalog](https://data.source.coop/fieldmaps/subnational/catalog.json)
(ODbL-1.0). Its `adm1_polygons` asset is {p['n_oblasts']} oblast polygons for
Ukraine, with columns including `adm1_name`, `adm1_pcode`, `adm0_name`,
`area_sqkm` and `geometry`.

## Why not the global file

`global/adm1-polygons` (883 MB, every country) has no row-group pruning by
country: tested 2026-12-11, a Ukraine-filtered point-in-polygon join against
it took 95 seconds. The per-country file at `iso3/ukr` runs the same join in
about 4 seconds. Use the per-country file for any country-specific query;
reach for the global file only when a query genuinely spans several
countries at once, and expect it to be slow.

## Recipe

Tested against the live upstream file and this catalog's own published
`ucdp-ged`. `INSTALL spatial`/`httpfs` are needed for `ST_Within` and for
reading a remote parquet file.

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

WITH oblasts AS (
    SELECT adm1_name, adm1_pcode, geometry
    FROM read_parquet('{UPSTREAM_DATA}')
), events AS (
    SELECT event_id, best, geometry
    FROM read_parquet('{ged_url}')
    WHERE country = 'Ukraine'
      AND longitude BETWEEN {UKR_BBOX[0]} AND {UKR_BBOX[2]}
      AND latitude BETWEEN {UKR_BBOX[1]} AND {UKR_BBOX[3]}
)
SELECT o.adm1_name, o.adm1_pcode, count(*) AS events, sum(e.best) AS deaths
FROM events e JOIN oblasts o ON ST_Within(e.geometry, o.geometry)
GROUP BY 1, 2 ORDER BY 3 DESC LIMIT 20;
```

## Quirks that change a query

- The longitude/latitude prefilter on `events` runs before `ST_Within`, per
  the catalog's performance rule: never call a spatial predicate without a
  coordinate-range prefilter first.
- `ST_Within` needs both geometries in the same CRS. Both files are CRS84
  (longitude, latitude); do not relabel either as `EPSG:4326`, which swaps
  the axes under `ST_Transform`.
- A handful of `ucdp-ged` events near the coast or a contested boundary can
  fall just outside every oblast polygon (`ST_Within` is strict containment,
  not nearest); such rows are silently dropped by the `JOIN`, not errored.
  Use a `LEFT JOIN` if you need to see them.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md (reference, no data)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

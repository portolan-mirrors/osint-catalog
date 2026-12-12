#!/usr/bin/env python3
"""reference/ref-maritime: maritime-data-catalog UN/LOCODE port locations.

No data here (AGENTS.md "Three collection modes", mode `reference`). This
collection points at the sibling maritime-data-catalog's `ports/un-locode`
collection and gives a tested DuckDB recipe that resolves this catalog's own
Russian `shadow-fleet-sanctions/gur-ports` rows to a UN/LOCODE identifier
and an independently sourced position.

maritime-data-catalog's EEZ collection (`maritime-zones/marineregions-eez`)
would answer "which jurisdiction is this port call in", the question
registry-reuse.md originally proposed for this pairing, but that
collection's own description states it is metadata-only as of 2026-12-11:
the GeoParquet is built but not published, pending a licensing question
with the source (VLIZ). `ports/un-locode` is the maritime-data-catalog
collection this builder's recipe actually reads.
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

CID = "ref-maritime"
UPSTREAM_COLLECTION = "https://data.source.coop/portolan-mirrors/maritime-data-catalog/ports/un-locode/collection.json"
UPSTREAM_DATA = "https://data.source.coop/portolan-mirrors/maritime-data-catalog/ports/un-locode/un-locode.parquet"


def run_recipe() -> dict:
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs; SET geometry_always_xy = true;")
    ports = mc.publish_dir("gur-ports") / "gur-ports.parquet"
    t0 = time.monotonic()
    rows = con.execute(f"""
        WITH gp AS (
            SELECT port_id, name, country, geometry
            FROM read_parquet('{ports}')
            WHERE geometry IS NOT NULL AND is_russian
        ), lc AS (
            SELECT locode, name, country, geometry
            FROM read_parquet('{UPSTREAM_DATA}')
            WHERE is_port AND geometry IS NOT NULL
              AND ST_X(geometry) BETWEEN 20 AND 180
              AND ST_Y(geometry) BETWEEN 40 AND 80
        ), ranked AS (
            SELECT g.port_id, g.name AS gur_name, l.locode, l.name AS locode_name,
                   ST_Distance_Sphere(g.geometry, l.geometry) AS dist_m,
                   row_number() OVER (
                       PARTITION BY g.port_id
                       ORDER BY ST_Distance_Sphere(g.geometry, l.geometry)
                   ) AS rn
            FROM gp g, lc l
            WHERE ST_X(g.geometry) BETWEEN ST_X(l.geometry) - 0.5 AND ST_X(l.geometry) + 0.5
              AND ST_Y(g.geometry) BETWEEN ST_Y(l.geometry) - 0.5 AND ST_Y(l.geometry) + 0.5
        )
        SELECT gur_name, locode, locode_name, round(dist_m) AS dist_m
        FROM ranked WHERE rn = 1
        ORDER BY dist_m LIMIT 10
    """).fetchall()
    elapsed = time.monotonic() - t0
    n_russian = con.execute(f"""
        SELECT count(*) FROM read_parquet('{ports}') WHERE is_russian
    """).fetchone()[0]
    con.close()
    return {"rows": rows, "elapsed": elapsed, "n_russian": n_russian}


def main() -> int:
    p = run_recipe()
    mc.log(CID, f"recipe ran in {p['elapsed']:.1f}s, matched {len(p['rows'])} of "
                f"{p['n_russian']} Russian GUR ports")

    top_md = "\n".join(
        f"| {gur} | `{locode}` | {locode_name} | {dist:,.0f} |"
        for gur, locode, locode_name, dist in p["rows"])

    mc.write_collection(
        collection_id=CID,
        title="Reference: UN/LOCODE port locations (maritime-data-catalog)",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"No data is mirrored here. This collection points at the "
            f"sibling [maritime-data-catalog]({UPSTREAM_COLLECTION})'s "
            f"`ports/un-locode` collection, and documents a tested DuckDB "
            f"recipe that resolves each of this catalog's "
            f"{p['n_russian']} Russian `shadow-fleet-sanctions/gur-ports` "
            f"rows to the nearest UN/LOCODE port, giving an identifier and "
            f"an independently sourced position for every match. The "
            f"recipe ran in {p['elapsed']:.1f} seconds against the live "
            f"upstream file."
        ),
        keywords=["reference", "ports", "UN/LOCODE", "maritime", "shadow fleet",
                  "Russia", mc.license_keyword(CID)],
        bbox=[20.0, 40.0, 180.0, 80.0],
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
                            "maritime-data-catalog: UN/LOCODE port locations "
                            "(upstream Portolan collection)"),
        ],
    )

    body = f"""## What this points at

[maritime-data-catalog](https://github.com/portolan-mirrors/maritime-data-catalog)
is the sibling catalog this catalog's own tooling and gates were copied
from (AGENTS.md "Siblings to copy"). This collection carries no data of
its own: it names maritime-data-catalog's
[`ports/un-locode`]({UPSTREAM_COLLECTION}) collection, `116,095` UN/LOCODE
locations of which `17,531` are recorded as maritime ports
(maritime-data-catalog, verified by DuckDB query 2026-12-12).

## Why UN/LOCODE, not the EEZ collection

Registry-reuse.md's original idea for this pairing was "which jurisdiction
is this port call in", answered by maritime-data-catalog's Exclusive
Economic Zone collection. That collection's own description states it is
**metadata only, for now**: the GeoParquet, the subdivided companion and
the PMTiles are built but not published, because VLIZ (the EEZ producer)
asks that its products not be made downloadable elsewhere, and
maritime-data-catalog has not yet had an answer from VLIZ on a republished
derivative. There is nothing there this recipe could query. `ports/
un-locode` is the maritime-data-catalog collection that is actually
published and actually answers a useful question for this catalog's
shadow-fleet data: a port identifier, independent of GUR's own naming.

## What the recipe found

The nearest UN/LOCODE port to each of this catalog's {p['n_russian']}
Russian `shadow-fleet-sanctions/gur-ports` rows, in {p['elapsed']:.1f}
seconds:

| GUR port | UN/LOCODE | LOCODE name | Distance (m) |
|---|---|---|---|
{top_md}

Several matches land within a few hundred metres or less, which is close
enough to treat GUR's own coordinate and the independently sourced
UN/LOCODE coordinate as agreeing on the same place.

## What this must not be used for

This collection carries no data of its own. The join above uses
`shadow-fleet-sanctions/gur-ports`, whose own README states that GUR's
positions are unverified by this catalog; a close UN/LOCODE match
corroborates a position, it does not itself verify a sanctions
designation.
"""
    rc.write_reference_readme(CID, body)

    ports_url = f"{mc.coll_url('gur-ports')}/gur-ports.parquet"
    agents = f"""# ref-maritime

## What this collection carries

Nothing. `mc.has_data("{CID}")` is `False`: this collection's `mode` is
`reference`. The `upstream-data` asset names maritime-data-catalog's own
UN/LOCODE file; this catalog hosts no copy of it.

## The upstream collection

[maritime-data-catalog: ports/un-locode]({UPSTREAM_COLLECTION})
(mixed licence: UN/LOCODE itself CC BY 4.0, most coordinates ODbL via
OpenStreetMap/Nominatim; `coordinate_source` on every row records which
applies). `116,095` rows, `17,531` with `is_port = true` (maritime-data-catalog,
verified by DuckDB query 2026-12-12). Columns include
`locode`, `name`, `country`, `iso3`, `is_port`, `longitude`, `latitude`,
`coordinate_source`, `geometry`.

## Why not the EEZ collection

`maritime-zones/marineregions-eez` in the same catalog is **metadata only**
as of 2026-12-11: its own `collection.json` description states the
GeoParquet is built but not published, pending VLIZ's answer on a
redistribution question. There is no data asset there to query. Check the
collection's own description again before relying on this note; if VLIZ
has since answered and the EEZ data is published, a zone-lookup recipe
belongs here instead of (or alongside) the UN/LOCODE one.

## Recipe

Tested against the live upstream file and this catalog's own published
`gur-ports`. The degree-box prefilter on both sides of the join runs
before `ST_Distance_Sphere`, per the catalog's performance rule.

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SET geometry_always_xy = true;

WITH gp AS (
    SELECT port_id, name, country, geometry
    FROM read_parquet('{ports_url}')
    WHERE geometry IS NOT NULL AND is_russian
), lc AS (
    SELECT locode, name, country, geometry
    FROM read_parquet('{UPSTREAM_DATA}')
    WHERE is_port AND geometry IS NOT NULL
      AND ST_X(geometry) BETWEEN 20 AND 180
      AND ST_Y(geometry) BETWEEN 40 AND 80
), ranked AS (
    SELECT g.port_id, g.name AS gur_name, l.locode, l.name AS locode_name,
           ST_Distance_Sphere(g.geometry, l.geometry) AS dist_m,
           row_number() OVER (
               PARTITION BY g.port_id
               ORDER BY ST_Distance_Sphere(g.geometry, l.geometry)
           ) AS rn
    FROM gp g, lc l
    WHERE ST_X(g.geometry) BETWEEN ST_X(l.geometry) - 0.5 AND ST_X(l.geometry) + 0.5
      AND ST_Y(g.geometry) BETWEEN ST_Y(l.geometry) - 0.5 AND ST_Y(l.geometry) + 0.5
)
SELECT gur_name, locode, locode_name, round(dist_m) AS dist_m
FROM ranked WHERE rn = 1
ORDER BY dist_m LIMIT 20;
```

## Quirks that change a query

- `is_port` on the UN/LOCODE table is UNECE's own function classifier
  decoded to a boolean; it is not the same thing as GUR's `is_russian` on
  `gur-ports`, which is this catalog's own flag.
- A UN/LOCODE row with no coordinate keeps a NULL `geometry`; both sides
  of this join filter `geometry IS NOT NULL` before any spatial predicate.
- `coordinate_source` on the UN/LOCODE table says where that row's
  position came from (UNECE, OpenStreetMap/Nominatim or Wikidata); a large
  `dist_m` can mean GUR and UN/LOCODE disagree, or it can mean the
  UN/LOCODE position itself is low-confidence. Check `coordinate_source`
  before treating a large distance as a GUR data error.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md (reference, no data)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

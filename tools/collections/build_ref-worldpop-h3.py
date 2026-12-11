#!/usr/bin/env python3
"""reference/ref-worldpop-h3: WorldPop 2025 on H3 (WorldPop R2025A).

No data here (AGENTS.md "Three collection modes", mode `reference`). This
collection points at WorldPop's Global2 population estimates on H3,
already published as a Portolan catalog
(https://parquetry.geomermaids.com/worldpop/catalog/catalog.json), and gives
a tested DuckDB recipe that joins its H3 resolution 7 population cells to
this catalog's own `conflict-events/ucdp-ged` collection, using duckdb's
community `h3` extension to compute each event's H3 cell.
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

CID = "ref-worldpop-h3"
UPSTREAM_COLLECTION = "https://parquetry.geomermaids.com/worldpop/catalog/worldpop_2025/collection.json"
UPSTREAM_DATA = "https://parquetry.geomermaids.com/worldpop/R2025A/2025/country=UKR/worldpop_2025.parquet"
H3_RESOLUTION = 7


def run_recipe() -> dict:
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs; "
                "INSTALL h3 FROM community; LOAD h3;")
    ged = mc.publish_dir("ucdp-ged") / "ucdp-ged.parquet"
    t0 = time.monotonic()
    rows = con.execute(f"""
        WITH events AS (
            SELECT event_id, event_date, best,
                   h3_latlng_to_cell_string(latitude, longitude, {H3_RESOLUTION}) AS h3
            FROM read_parquet('{ged}')
            WHERE country = 'Ukraine'
        ), pop AS (
            SELECT h3, population FROM read_parquet('{UPSTREAM_DATA}')
        )
        SELECT e.h3, count(*) AS events, sum(e.best) AS deaths, any_value(p.population) AS cell_population
        FROM events e JOIN pop p USING (h3)
        GROUP BY 1 ORDER BY 2 DESC LIMIT 10
    """).fetchall()
    elapsed = time.monotonic() - t0
    n_cells = con.execute(f"SELECT count(*) FROM read_parquet('{UPSTREAM_DATA}')").fetchone()[0]
    con.close()
    return {"rows": rows, "elapsed": elapsed, "n_cells": n_cells}


def main() -> int:
    p = run_recipe()
    mc.log(CID, f"recipe ran in {p['elapsed']:.1f}s against {p['n_cells']} Ukraine H3 cells")

    top_md = "\n".join(
        f"| `{h3}` | {events:,} | {deaths:,} | {pop:,.0f} |"
        for h3, events, deaths, pop in p["rows"])

    mc.write_collection(
        collection_id=CID,
        title="Reference: WorldPop 2025 on H3 (WorldPop R2025A)",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"No data is mirrored here. This collection points at WorldPop's "
            f"Global2 R2025A population estimates summed on H3 cells, already "
            f"published as a Portolan catalog at "
            f"[{UPSTREAM_COLLECTION}]({UPSTREAM_COLLECTION}), and documents a "
            f"tested DuckDB recipe that joins its {p['n_cells']:,} Ukraine H3 "
            f"resolution {H3_RESOLUTION} cells to this catalog's own "
            f"`conflict-events/ucdp-ged` collection, computing each event's H3 "
            f"cell with duckdb's community `h3` extension. The recipe ran in "
            f"{p['elapsed']:.1f} seconds against the live upstream file."
        ),
        keywords=["reference", "population", "WorldPop", "H3", "Ukraine",
                  mc.license_keyword(CID)],
        bbox=[22.0, 44.3, 40.3, 52.5],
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
                            "WorldPop 2025 on H3 (upstream Portolan collection)"),
        ],
    )

    body = f"""## What this points at

The [WorldPop H3 mirror](https://parquetry.geomermaids.com/worldpop/catalog/catalog.json)
sums WorldPop's Global2 population estimates (R2025A) onto H3 cells
worldwide: people, age groups and sex, per country and for the world. This
collection carries no data of its own: it names the
[`worldpop_2025`]({UPSTREAM_COLLECTION}) collection, and in particular its
per-country file for Ukraine, at H3 resolution {H3_RESOLUTION} (about 5 km2
per cell); the world file is a coarser resolution 5 (about 250 km2).

## What the recipe found

Computing the H3 resolution {H3_RESOLUTION} cell for every
`conflict-events/ucdp-ged` event in Ukraine and joining it to WorldPop's
own `h3` column, in {p['elapsed']:.1f} seconds:

| H3 cell | Events | Deaths (`best`) | Cell population |
|---|---|---|---|
{top_md}

A dense H3 cell with few events but high population is a candidate
denominator cell: events per capita, not just a raw count.

## Quirks

- The per-country file is H3 resolution {H3_RESOLUTION}. The world file
  (not used by this recipe) is resolution 5, a different cell size: do not
  join a resolution-5 world row to a resolution-7 per-country row by
  `h3` text equality, they are different cells covering different areas.
- `h3_latlng_to_cell_string` needs duckdb's **community** `h3` extension
  (`INSTALL h3 FROM community`), not the core `spatial` extension.

## What this must not be used for

This collection carries no incident data of its own. The join above uses
`conflict-events/ucdp-ged`, whose own README states its use restrictions.
"""
    rc.write_reference_readme(CID, body)

    ged_url = f"{mc.coll_url('ucdp-ged')}/ucdp-ged.parquet"
    agents = f"""# ref-worldpop-h3

## What this collection carries

Nothing. `mc.has_data("{CID}")` is `False`: this collection's `mode` is
`reference`. The `upstream-data` asset names WorldPop's own per-country
file for Ukraine; this catalog hosts no copy of it.

## The upstream collection

[WorldPop 2025 on H3]({UPSTREAM_COLLECTION}) (CC BY 4.0). The collection
publishes one world file at H3 resolution 5 and one file per country (ISO3
code) at H3 resolution {H3_RESOLUTION}. Columns: `h3`, `country`,
`population`, `pop_0_14`, `pop_15_64`, `pop_65_plus`, `pop_80_plus`,
`female`, `male`, `area_km2`, `lon`, `lat`, `bbox`, `geometry`.

## Recipe

Tested against the live upstream per-country file and this catalog's own
published `ucdp-ged`. Needs the community `h3` extension, not `spatial`'s
own H3 support (there is none): `INSTALL h3 FROM community`.

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
INSTALL h3 FROM community; LOAD h3;

WITH events AS (
    SELECT event_id, event_date, best,
           h3_latlng_to_cell_string(latitude, longitude, {H3_RESOLUTION}) AS h3
    FROM read_parquet('{ged_url}')
    WHERE country = 'Ukraine'
), pop AS (
    SELECT h3, population FROM read_parquet('{UPSTREAM_DATA}')
)
SELECT e.h3, count(*) AS events, sum(e.best) AS deaths,
       any_value(p.population) AS cell_population
FROM events e JOIN pop p USING (h3)
GROUP BY 1 ORDER BY 2 DESC LIMIT 20;
```

## Quirks that change a query

- `h3_latlng_to_cell_string(lat, lon, resolution)` takes latitude first,
  longitude second: the opposite order from a GeoParquet point's
  `(longitude, latitude)`. Getting this backwards silently returns a cell
  on the wrong side of the world rather than erroring.
- Join on the `h3` text column, not on a cast to the H3 integer id: the
  upstream file stores `h3` as `VARCHAR`.
- A resolution-7 cell is about 5 km2. An event near a cell boundary can
  fall in a different cell from a nearby event a few hundred metres away;
  treat `cell_population` as a neighbourhood denominator, not a precise
  count for the event's exact point.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md (reference, no data)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

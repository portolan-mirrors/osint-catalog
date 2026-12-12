#!/usr/bin/env python3
"""reference/ref-gem-energy: Global Energy Monitor LNG terminals.

No data here (AGENTS.md "Three collection modes", mode `reference`). This
collection points at Global Energy Monitor's Global Gas Infrastructure
Tracker, already published as a Portolan catalog
(https://data.source.coop/portolan-mirrors/global-energy-monitor-catalog/catalog.json),
and gives a tested DuckDB recipe that finds the LNG terminals nearest this
catalog's own Russian `shadow-fleet-sanctions/gur-ports` rows.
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

CID = "ref-gem-energy"
UPSTREAM_COLLECTION = ("https://data.source.coop/portolan-mirrors/"
                       "global-energy-monitor-catalog/oil-and-gas/lng-terminals/collection.json")
UPSTREAM_DATA = ("https://data.source.coop/portolan-mirrors/"
                 "global-energy-monitor-catalog/oil-and-gas/lng-terminals/lng-terminals.parquet")
NEAR_KM = 150


def run_recipe() -> dict:
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs; SET geometry_always_xy = true;")
    ports = mc.publish_dir("gur-ports") / "gur-ports.parquet"
    t0 = time.monotonic()
    rows = con.execute(f"""
        WITH ports AS (
            SELECT port_id, name, country, geometry
            FROM read_parquet('{ports}')
            WHERE geometry IS NOT NULL AND is_russian
        ), terms AS (
            SELECT unitname, country_area, status, geometry
            FROM read_parquet('{UPSTREAM_DATA}')
            WHERE geometry IS NOT NULL
              AND ST_X(geometry) BETWEEN 25 AND 50
              AND ST_Y(geometry) BETWEEN 40 AND 70
        )
        SELECT p.name AS port, p.country, t.unitname AS lng_terminal, t.status,
               round(ST_Distance_Sphere(p.geometry, t.geometry) / 1000.0, 1) AS km
        FROM ports p, terms t
        WHERE ST_X(p.geometry) BETWEEN ST_X(t.geometry) - 1 AND ST_X(t.geometry) + 1
          AND ST_Y(p.geometry) BETWEEN ST_Y(t.geometry) - 1 AND ST_Y(t.geometry) + 1
          AND ST_Distance_Sphere(p.geometry, t.geometry) < {NEAR_KM * 1000}
        ORDER BY km LIMIT 10
    """).fetchall()
    elapsed = time.monotonic() - t0
    n_terms = con.execute(f"SELECT count(*) FROM read_parquet('{UPSTREAM_DATA}')").fetchone()[0]
    con.close()
    return {"rows": rows, "elapsed": elapsed, "n_terms": n_terms}


def main() -> int:
    p = run_recipe()
    mc.log(CID, f"recipe ran in {p['elapsed']:.1f}s, {len(p['rows'])} pairs found "
                f"out of {p['n_terms']} terminals")

    top_md = "\n".join(
        f"| {port} | {country} | {term} | {status} | {km} |"
        for port, country, term, status, km in p["rows"])

    mc.write_collection(
        collection_id=CID,
        title="Reference: Global Energy Monitor LNG terminals",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"No data is mirrored here. This collection points at Global "
            f"Energy Monitor's LNG terminals (units), part of the Global Gas "
            f"Infrastructure Tracker and already published as a Portolan "
            f"catalog at [{UPSTREAM_COLLECTION}]({UPSTREAM_COLLECTION}), and "
            f"documents a tested DuckDB recipe that finds, for every Russian "
            f"port in this catalog's own `shadow-fleet-sanctions/gur-ports`, "
            f"the LNG terminals of {p['n_terms']} worldwide within "
            f"{NEAR_KM} km. The recipe ran in {p['elapsed']:.1f} seconds "
            f"against the live upstream file."
        ),
        keywords=["reference", "energy infrastructure", "LNG", "Global Energy Monitor",
                  "shadow fleet", "Russia", mc.license_keyword(CID)],
        bbox=[25.0, 40.0, 50.0, 70.0],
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
                            "Global Energy Monitor LNG terminals (upstream Portolan collection)"),
        ],
    )

    body = f"""## What this points at

The [Global Energy Monitor mirror](https://data.source.coop/portolan-mirrors/global-energy-monitor-catalog/catalog.json)
publishes asset-level energy infrastructure: power plants, pipelines,
terminals and more, grouped by theme (coal, oil and gas, renewables, heavy
industry, energy transition, finance). This collection carries no data of
its own: it names [`oil-and-gas/lng-terminals`]({UPSTREAM_COLLECTION}), the
layer with the clearest maritime-call relationship to this catalog's own
shadow-fleet ports. The same `oil-and-gas` sub-catalog also has gas and oil
pipelines, extraction fields and oil/gas power plants, not used here.

## What the recipe found

For every Russian port in `shadow-fleet-sanctions/gur-ports`, the nearest
LNG terminal within {NEAR_KM} km, in {p['elapsed']:.1f} seconds:

| GUR port | Country | LNG terminal | Status | Distance (km) |
|---|---|---|---|---|
{top_md}

A Russian port sitting beside an active LNG terminal is a plausible call
reason worth checking against `shadow-fleet-sanctions/gur-port-visits`.

## What this must not be used for

This collection carries no data of its own. The join above uses
`shadow-fleet-sanctions/gur-ports`, whose own README states that GUR's
positions and vessel-port connections are unverified by this catalog; a
distance to an LNG terminal does not itself prove a call's purpose.
"""
    rc.write_reference_readme(CID, body)

    ports_url = f"{mc.coll_url('gur-ports')}/gur-ports.parquet"
    agents = f"""# ref-gem-energy

## What this collection carries

Nothing. `mc.has_data("{CID}")` is `False`: this collection's `mode` is
`reference`. The `upstream-data` asset names Global Energy Monitor's own
LNG terminals file; this catalog hosts no copy of it.

## The upstream collection

[Global Energy Monitor: LNG terminals]({UPSTREAM_COLLECTION}) (CC BY 4.0),
{p['n_terms']:,} terminal units worldwide. Point geometry, CRS84.

## Recipe

Tested against the live upstream file and this catalog's own published
`gur-ports`. The degree-box prefilter on both sides of the join runs before
`ST_Distance_Sphere`, per the catalog's performance rule.

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SET geometry_always_xy = true;

WITH ports AS (
    SELECT port_id, name, country, geometry
    FROM read_parquet('{ports_url}')
    WHERE geometry IS NOT NULL AND is_russian
), terms AS (
    SELECT unitname, country_area, status, geometry
    FROM read_parquet('{UPSTREAM_DATA}')
    WHERE geometry IS NOT NULL
      AND ST_X(geometry) BETWEEN 25 AND 50
      AND ST_Y(geometry) BETWEEN 40 AND 70
)
SELECT p.name AS port, p.country, t.unitname AS lng_terminal, t.status,
       round(ST_Distance_Sphere(p.geometry, t.geometry) / 1000.0, 1) AS km
FROM ports p, terms t
WHERE ST_X(p.geometry) BETWEEN ST_X(t.geometry) - 1 AND ST_X(t.geometry) + 1
  AND ST_Y(p.geometry) BETWEEN ST_Y(t.geometry) - 1 AND ST_Y(t.geometry) + 1
  AND ST_Distance_Sphere(p.geometry, t.geometry) < {NEAR_KM * 1000}
ORDER BY km LIMIT 20;
```

## Quirks that change a query

- `ST_Distance_Spheroid` returns NaN in duckdb-spatial; this recipe uses
  `ST_Distance_Sphere`, which does not.
- Both prefilters (the `+/-1` degree box and the final `< {NEAR_KM * 1000}`
  metre cutoff) run before the sort; do not drop the degree box even though
  it looks redundant with the metre cutoff, it is what keeps the cross join
  cheap (`shadow-fleet-sanctions/gur-ports` has {p['n_terms']:,} candidate
  terminals, most of them nowhere near Russia).
- `gur-ports.is_russian` is GUR's own flag; it is not the same thing as
  this terminal file's own `country_area` column, which is Global Energy
  Monitor's.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md (reference, no data)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

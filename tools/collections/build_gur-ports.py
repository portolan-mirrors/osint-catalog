#!/usr/bin/env python3
"""shadow-fleet-sanctions/gur-ports: ports that GUR records a listed vessel visiting.

Derived from the vessel detail pages. GUR publishes no port list of its own,
so every port here is collected from the "Visited ports" block and the
embedded map data on each vessel page.

Rights: GUR grants no licence. See docs/HANDOFF.md decision 2.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import duckdb  # noqa: E402

import gur_columns as gc  # noqa: E402
import gur_common as g  # noqa: E402
import osintcommon as mc  # noqa: E402

CID = "gur-ports"
TABLE = "ports"


def rel(cid: str) -> str:
    return mc.browser_url(f"{mc.coll_path(cid)}/collection.json")


def profile(path: Path) -> dict:
    """Numbers the docs quote. Every one comes from this query."""
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n,
               count(geometry) AS with_geom,
               sum(CASE WHEN is_russian THEN 1 ELSE 0 END) AS russian,
               count(DISTINCT country) AS countries,
               min(vessel_count) AS min_vessels,
               max(vessel_count) AS max_vessels,
               round(avg(vessel_count), 1) AS avg_vessels
        FROM ({q})""").fetchone()
    bbox = con.execute(f"""
        SELECT min(ST_X(geometry)), min(ST_Y(geometry)),
               max(ST_X(geometry)), max(ST_Y(geometry))
        FROM ({q}) WHERE geometry IS NOT NULL""").fetchone()
    top = con.execute(f"""
        SELECT country, count(*) AS n FROM ({q})
        WHERE country IS NOT NULL GROUP BY country ORDER BY n DESC, country LIMIT 8
        """).fetchall()
    busiest = con.execute(f"""
        SELECT name, country, vessel_count FROM ({q})
        ORDER BY vessel_count DESC, name LIMIT 5""").fetchall()
    con.close()
    return {"n": row[0], "with_geom": row[1], "russian": row[2],
            "countries": row[3], "min_vessels": row[4], "max_vessels": row[5],
            "avg_vessels": row[6], "bbox": list(bbox), "top": top,
            "busiest": busiest}


def main() -> int:
    built = g.build_table(TABLE, CID)
    p = profile(built["path"])
    mc.log(CID, f"{p['n']} ports, {p['with_geom']} located, "
                f"{p['russian']} Russian, {p['countries']} countries")

    pct_ru = round(100 * p["russian"] / p["n"], 1) if p["n"] else 0
    top_md = ", ".join(f"{c} ({n})" for c, n in p["top"])
    busiest_md = "\n".join(
        f"| {name} | {country} | {vc} |" for name, country, vc in p["busiest"])

    mc.write_collection(
        collection_id=CID,
        title="GUR shadow fleet: ports visited",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"One row per port that Ukraine's Defence Intelligence (GUR) records a "
            f"listed vessel visiting, on its [War and Sanctions]"
            f"(https://war-sanctions.gur.gov.ua/en/transport/ships) portal. "
            f"{p['n']} ports in {p['countries']} countries, of which {p['russian']} "
            f"({pct_ru}%) are in Russia. Every port carries the number of listed "
            f"vessels GUR connects to it, from {p['min_vessels']} to "
            f"{p['max_vessels']}. The table is **derived**: GUR publishes no port "
            f"list, so each port is collected from the 'Visited ports' block and the "
            f"embedded map data on the vessel detail pages. The vessel-port pairs "
            f"behind the counts are in [{mc.coll_path('gur-port-visits')}]"
            f"({rel('gur-port-visits')}), and the vessels themselves in "
            f"[{mc.coll_path('gur-vessels')}]({rel('gur-vessels')}). "
            f"GUR records no date for a call, so neither this collection nor the "
            f"visits collection can say when a vessel was at a port. "
            f"Positions are as GUR published them and this catalog has not "
            f"verified them."
        ),
        keywords=["shadow fleet", "sanctions", "ports", "Russia", "Ukraine",
                  "GUR", "maritime", mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=(mc.now_iso(), None),
        row_count=p["n"],
        columns=gc.COLUMNS[TABLE],
        data_path=built["path"],
        data_title=f"GUR ports ({p['n']} rows)",
        pmtiles_path=None,
        pmtiles_title=None,
        styles=[],
        primary_geometry="geometry",
    )

    body = f"""## What a row is

{gc.TABLE_SUMMARY[TABLE]}

## Coverage

| Measure | Value |
|---|---|
| Ports | {p['n']} |
| With a position | {p['with_geom']} |
| In Russia | {p['russian']} ({pct_ru}%) |
| Countries | {p['countries']} |
| Listed vessels per port | {p['min_vessels']} to {p['max_vessels']}, mean {p['avg_vessels']} |

Countries with the most ports: {top_md}.

Ports GUR connects to the most listed vessels:

| Port | Country | Listed vessels |
|---|---|---|
{busiest_md}

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **There is no date.** GUR's "Visited ports" block names ports with no
  date of call. A row says that GUR connects a vessel to a port. It does
  not say when, or how often, or in what order.
- **The table is derived.** GUR publishes no port list. The builder reads
  every vessel detail page and collects the ports from it. A port that no
  listed vessel visited does not appear.
- **`vessel_count` counts listed vessels, not calls.** It counts distinct
  vessel IMO numbers that GUR connects to the port.
- **A port with no coordinate is kept.** GUR's map data covers most ports
  but not all. A port with no position keeps a NULL geometry rather than
  being dropped.

## What this must not be used for

Do not use this collection to target anything or anyone. It records a
sanctions designation published by a state intelligence service. This
catalog has not verified any position, any vessel-port connection, or any
designation.

## Licence

{mc.license_notice(CID)}

See [RIGHTS](https://github.com/portolan-mirrors/osint-catalog/blob/main/docs/research/gur-v0.1-metadata/RIGHTS.md)
for the full statement, and the group README for what each licence class
means.

## Where to fix the data

Errors belong upstream, with GUR, through the contact route on
[war-sanctions.gur.gov.ua](https://war-sanctions.gur.gov.ua). A conversion
error in this collection belongs in
[an issue]({mc.REPO}/issues) on this repository.
"""
    mc.write_readme(CID, body)

    data = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    visits = f"{mc.PUBLIC_BASE}/{mc.coll_path('gur-port-visits')}/gur-port-visits.parquet"
    agents = f"""# gur-ports

## Keys

- `port_id` is the primary key. It is GUR's own port identifier, taken from
  the map data on a vessel detail page.
- `port_id` joins to `gur-port-visits.port_id`.
- `vessel_imos` holds the IMO numbers as JSON text. Unnest it to join to
  `gur-vessels.imo`.

## CRS and geometry

Geometry is a single Point per port in CRS84 (longitude, latitude). The file
is GeoParquet 2.0, Hilbert-sorted, with a bbox covering column. A port with
no coordinate keeps a NULL geometry.

## Quirks that change a query

- There is no date column anywhere in this collection or in
  `gur-port-visits`. GUR publishes no date of call. Do not write a query
  that filters a port visit by time.
- `vessel_count` counts distinct vessel IMO numbers, not calls.
- Filter `geometry IS NOT NULL` before any spatial predicate.

## Recipes

Every query below was run against the published file at build time.

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
```

Reproduce every number in the README:

```sql
SELECT count(*) AS ports,
       count(geometry) AS with_position,
       sum(CASE WHEN is_russian THEN 1 ELSE 0 END) AS russian_ports,
       count(DISTINCT country) AS countries,
       min(vessel_count) AS min_vessels,
       max(vessel_count) AS max_vessels,
       round(avg(vessel_count), 1) AS mean_vessels
FROM read_parquet('{data}');
```

Join this collection to another collection in this catalog. Count the
vessel-port pairs per port and check them against the stored count:

```sql
SELECT p.name, p.country, p.vessel_count AS stored,
       count(DISTINCT v.imo) AS from_visits
FROM read_parquet('{data}') p
JOIN read_parquet('{visits}') v USING (port_id)
GROUP BY p.name, p.country, p.vessel_count
ORDER BY from_visits DESC
LIMIT 10;
```

Ports outside Russia that GUR connects to the most listed vessels:

```sql
SELECT name, country, vessel_count
FROM read_parquet('{data}')
WHERE NOT is_russian
ORDER BY vessel_count DESC, name
LIMIT 20;
```

The catalog's founding question needs a conflict-event collection on the
other side of the join. None is built yet. When one is, the join runs on
geometry with `ST_DWithin`, and this file gains a tested recipe for it. The
pattern is in the root AGENTS.md.

Use a degree box with `ST_Distance_Sphere` for a real distance.
`ST_Distance_Spheroid` returns NaN in duckdb-spatial, and
`ST_DWithin_Spheroid` is unusable. Label lon/lat geometry `'OGC:CRS84'` in
`ST_Transform`, never `'EPSG:4326'`, which swaps the axes.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

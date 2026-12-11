#!/usr/bin/env python3
"""shadow-fleet-sanctions/gur-vessels: GUR's shadow-fleet vessel register.

One row per tanker that Ukraine's Defence Intelligence (GUR) lists on its
War and Sanctions portal. GUR publishes no coordinate for a vessel itself.
This catalog builds each vessel's geometry from the ports in its own
"Visited ports" list, so the position here is derived, not GUR's own.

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

CID = "gur-vessels"
TABLE = "vessels"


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
               sum(CASE WHEN shadow_fleet THEN 1 ELSE 0 END) AS shadow_fleet,
               sum(CASE WHEN sanctioned_eu THEN 1 ELSE 0 END) AS eu,
               sum(CASE WHEN sanctioned_us THEN 1 ELSE 0 END) AS us,
               sum(CASE WHEN sanctioned_uk THEN 1 ELSE 0 END) AS uk,
               sum(CASE WHEN sanctioned_ua THEN 1 ELSE 0 END) AS ua,
               sum(CASE WHEN sanctioned_ch THEN 1 ELSE 0 END) AS ch,
               sum(CASE WHEN sanctioned_ca THEN 1 ELSE 0 END) AS ca,
               sum(CASE WHEN sanctioned_eu OR sanctioned_us OR sanctioned_uk
                         OR sanctioned_ua OR sanctioned_ch OR sanctioned_ca
                    THEN 1 ELSE 0 END) AS sanctioned_any,
               sum(CASE WHEN ais_shutdown THEN 1 ELSE 0 END) AS ais_shutdown,
               sum(CASE WHEN calling_at_russian_ports THEN 1 ELSE 0 END) AS calling_russian,
               min(build_year) AS min_year,
               max(build_year) AS max_year
        FROM ({q})""").fetchone()
    bbox = con.execute(f"""
        SELECT min(ST_XMin(geometry)), min(ST_YMin(geometry)),
               max(ST_XMax(geometry)), max(ST_YMax(geometry))
        FROM ({q}) WHERE geometry IS NOT NULL""").fetchone()
    types = con.execute(f"""
        SELECT vessel_type, count(*) AS n FROM ({q})
        WHERE vessel_type IS NOT NULL GROUP BY vessel_type
        ORDER BY n DESC, vessel_type LIMIT 5""").fetchall()
    flags = con.execute(f"""
        SELECT flag_current, count(*) AS n FROM ({q})
        WHERE flag_current IS NOT NULL GROUP BY flag_current
        ORDER BY n DESC, flag_current LIMIT 5""").fetchall()
    con.close()
    return {"n": row[0], "with_geom": row[1], "shadow_fleet": row[2],
            "eu": row[3], "us": row[4], "uk": row[5], "ua": row[6], "ch": row[7],
            "ca": row[8], "sanctioned_any": row[9], "ais_shutdown": row[10],
            "calling_russian": row[11], "min_year": row[12], "max_year": row[13],
            "bbox": list(bbox), "types": types, "flags": flags}


def main() -> int:
    built = g.build_table(TABLE, CID)
    p = profile(built["path"])
    mc.log(CID, f"{p['n']} vessels, {p['with_geom']} with a derived position, "
                f"{p['shadow_fleet']} in GUR's shadow-fleet listing, "
                f"{p['sanctioned_any']} sanctioned by at least one authority")

    pct_geo = round(100 * p["with_geom"] / p["n"], 1) if p["n"] else 0
    pct_shadow = round(100 * p["shadow_fleet"] / p["n"], 1) if p["n"] else 0
    types_md = ", ".join(f"{t} ({n})" for t, n in p["types"])
    flags_md = ", ".join(f"{f} ({n})" for f, n in p["flags"])

    mc.write_collection(
        collection_id=CID,
        title="GUR shadow fleet: vessels",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"One row per tanker that Ukraine's Defence Intelligence (GUR) flags "
            f"as part of Russia's sanctions-evasion shadow fleet, on its [War and "
            f"Sanctions](https://war-sanctions.gur.gov.ua/en/transport/ships) "
            f"portal. {p['n']} vessels. {p['shadow_fleet']} of them ({pct_shadow}%) "
            f"also appear in GUR's separate shadow-fleet listing section. "
            f"{p['sanctioned_any']} are sanctioned by at least one of the EU, the "
            f"USA, the UK, Ukraine, Switzerland or Canada. **GUR publishes no "
            f"coordinate for a vessel itself.** Geometry here is derived: this "
            f"catalog builds a MultiPoint from the ports in the vessel's own "
            f"'Visited ports' list. {p['with_geom']} vessels ({pct_geo}%) have at "
            f"least one geocoded visited port, so they carry a position. The "
            f"rest carry a null geometry instead of being dropped. The "
            f"vessel-port pairs behind that position are in "
            f"[{mc.coll_path('gur-port-visits')}]({rel('gur-port-visits')}), and "
            f"the aggregated ports in [{mc.coll_path('gur-ports')}]"
            f"({rel('gur-ports')}). Positions are as GUR published them. This "
            f"catalog has not verified them."
        ),
        keywords=["shadow fleet", "sanctions", "vessels", "tankers", "Russia",
                  "Ukraine", "GUR", "maritime", mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=(mc.now_iso(), None),
        row_count=p["n"],
        columns=gc.COLUMNS[TABLE],
        data_path=built["path"],
        data_title=f"GUR vessels ({p['n']} rows)",
        # Styles and tiles follow a style-plan checkpoint with the maintainer,
        # which has not happened yet (BUILDER_BRIEF "Styles").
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
| Vessels | {p['n']} |
| With a derived position | {p['with_geom']} ({pct_geo}%) |
| In GUR's shadow-fleet listing | {p['shadow_fleet']} ({pct_shadow}%) |
| Sanctioned by at least one authority | {p['sanctioned_any']} |
| Sanctioned by the EU | {p['eu']} |
| Sanctioned by the USA | {p['us']} |
| Sanctioned by the UK | {p['uk']} |
| Sanctioned by Ukraine | {p['ua']} |
| Sanctioned by Switzerland | {p['ch']} |
| Sanctioned by Canada | {p['ca']} |
| Recorded an AIS shutdown | {p['ais_shutdown']} |
| Calling at Russian ports | {p['calling_russian']} |
| Build year range | {p['min_year']} to {p['max_year']} |

Vessel types with the most vessels: {types_md}.

Current flags with the most vessels: {flags_md}.

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **There is no vessel coordinate from GUR.** The vessel detail page
  carries no latitude or longitude for the vessel itself. This catalog
  builds a MultiPoint from the coordinates of the vessel's visited ports,
  in `visited_ports`. A vessel with no geocoded visited port keeps a null
  geometry rather than being dropped.
- **`shadow_fleet` is a separate GUR listing, not a label on this page.**
  GUR keeps shadow-fleet vessels in a second section of its site. This
  catalog computes the flag by matching ids across both listings.
- **The per-authority sanction flags are derived.** `sanctioned_eu`,
  `sanctioned_us`, `sanctioned_uk`, `sanctioned_ua`, `sanctioned_ch` and
  `sanctioned_ca` come from a text match against `sanctioned_by`. GUR does
  not publish a separate field per authority.
- **`builder` holds a yard, not a country.** GUR labels the field
  'Builder (country)', but the value is the yard's name, as in 'Koyo
  Dockyard Co. Ltd'. This collection holds no builder country, because
  GUR publishes none.
- **`build_year` holds the first of several years.** GUR gives '2011 /
  2015 / 2020' when a vessel was rebuilt. One vessel's page shows 2800,
  which is GUR's own error, so that row is null.

## What this must not be used for

Do not use this collection to target anything or anyone. It records a
sanctions designation published by a state intelligence service. This
catalog has not verified any derived position, any sanctions flag, or any
other value against GUR's own records.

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
    agents = f"""# gur-vessels

## Keys

- `imo` is the vessel's IMO number and the primary key. It joins to
  `gur-port-visits.imo`, and to the IMO numbers inside `gur-ports.vessel_imos`
  and `gur-companies.vessel_imos` (both stored as a JSON array of strings).
- `gur_id` is GUR's own internal id, taken from the vessel detail page URL.
  It joins to `gur-port-visits.vessel_gur_id` and `gur-masters.vessel_gur_id`.

## CRS and geometry

Geometry is a MultiPoint in CRS84 (longitude, latitude), one point per
geocoded port in `visited_ports`. GUR publishes no coordinate for a vessel
itself. This catalog builds the MultiPoint from the port positions also
published in `gur-port-visits` and `gur-ports`. A vessel with no geocoded
visited port keeps a null geometry. The file is GeoParquet 2.0,
Hilbert-sorted, with a bbox covering column.

## Quirks that change a query

- There is no vessel-level date column. `updated_date` and `scrape_date`
  are both plain text, not a parsed date. Re-check their format against
  the site before casting either one to DATE.
- A vessel's geometry is an aggregate of its visited ports, not a single
  reported location. `ST_Centroid(geometry)` is this catalog's summary of
  where the vessel has called, not a position GUR published.
- `sanctioned_eu`, `sanctioned_us`, `sanctioned_uk`, `sanctioned_ua`,
  `sanctioned_ch` and `sanctioned_ca` come from a case-insensitive text
  match against `sanctioned_by`, not a per-authority field GUR publishes.
- Filter `geometry IS NOT NULL` before any spatial predicate.

## Recipes

Every query below was run against the published file at build time.

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
```

Reproduce every number in the README:

```sql
SELECT count(*) AS vessels,
       count(geometry) AS with_position,
       sum(CASE WHEN shadow_fleet THEN 1 ELSE 0 END) AS shadow_fleet,
       sum(CASE WHEN sanctioned_eu OR sanctioned_us OR sanctioned_uk
                 OR sanctioned_ua OR sanctioned_ch OR sanctioned_ca
            THEN 1 ELSE 0 END) AS sanctioned_any,
       sum(CASE WHEN ais_shutdown THEN 1 ELSE 0 END) AS ais_shutdown,
       sum(CASE WHEN calling_at_russian_ports THEN 1 ELSE 0 END) AS calling_russian,
       min(build_year) AS min_build_year,
       max(build_year) AS max_build_year
FROM read_parquet('{data}');
```

Join this collection to another collection in this catalog. Count each
vessel's recorded port visits:

```sql
SELECT v.imo, v.name, count(DISTINCT p.port_id) AS visits_recorded
FROM read_parquet('{data}') v
JOIN read_parquet('{visits}') p ON p.imo = v.imo
GROUP BY v.imo, v.name
ORDER BY visits_recorded DESC
LIMIT 10;
```

Vessels sanctioned by the most of the six authorities this catalog flags:

```sql
SELECT name, imo,
       sanctioned_eu::INT + sanctioned_us::INT + sanctioned_uk::INT +
       sanctioned_ua::INT + sanctioned_ch::INT + sanctioned_ca::INT AS authorities
FROM read_parquet('{data}')
ORDER BY authorities DESC, name
LIMIT 20;
```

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

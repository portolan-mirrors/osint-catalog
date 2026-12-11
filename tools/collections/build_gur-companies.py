#!/usr/bin/env python3
"""shadow-fleet-sanctions/gur-companies: owners, managers and operators GUR names.

One row per company that GUR names as a ship owner, commercial manager or
safety manager of a shadow-fleet vessel. No GUR page lists companies on
its own: every row is derived from the ship_owner, commercial_manager and
safety_manager fields on vessel detail pages. This table carries no
geometry: a company has no location GUR publishes, only a country.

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

CID = "gur-companies"
TABLE = "companies"

# A non-spatial collection still needs a STAC spatial extent. The whole
# world is the honest answer; there is no geometry to compute a tighter one
# from (see maritime-data-catalog's build_mmsi-mid-flag-states.py for the
# same convention).
WORLD_BBOX = [-180.0, -90.0, 180.0, 90.0]


def rel(cid: str) -> str:
    return mc.browser_url(f"{mc.coll_path(cid)}/collection.json")


def profile(path: Path) -> dict:
    """Numbers the docs quote. Every one comes from this query."""
    con = duckdb.connect()
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n,
               count(DISTINCT country) AS countries,
               min(vessel_count) AS min_vessels,
               max(vessel_count) AS max_vessels,
               round(avg(vessel_count), 1) AS avg_vessels,
               sum(CASE WHEN roles LIKE '%"owner"%' THEN 1 ELSE 0 END) AS owners,
               sum(CASE WHEN roles LIKE '%"commercial_manager"%' THEN 1 ELSE 0 END) AS commercial,
               sum(CASE WHEN roles LIKE '%"safety_manager"%' THEN 1 ELSE 0 END) AS safety
        FROM ({q})""").fetchone()
    top = con.execute(f"""
        SELECT country, count(*) AS n FROM ({q})
        WHERE country IS NOT NULL GROUP BY country ORDER BY n DESC, country LIMIT 8
        """).fetchall()
    busiest = con.execute(f"""
        SELECT name, country, vessel_count FROM ({q})
        ORDER BY vessel_count DESC, name LIMIT 5""").fetchall()
    con.close()
    return {"n": row[0], "countries": row[1], "min_vessels": row[2],
            "max_vessels": row[3], "avg_vessels": row[4], "owners": row[5],
            "commercial": row[6], "safety": row[7], "top": top, "busiest": busiest}


def main() -> int:
    built = g.build_table(TABLE, CID)
    p = profile(built["path"])
    mc.log(CID, f"{p['n']} companies, {p['countries']} countries, "
                f"{p['owners']} owners, {p['commercial']} commercial managers, "
                f"{p['safety']} safety managers")

    top_md = ", ".join(f"{c} ({n})" for c, n in p["top"])
    busiest_md = "\n".join(
        f"| {name} | {country} | {vc} |" for name, country, vc in p["busiest"])

    mc.write_collection(
        collection_id=CID,
        title="GUR shadow fleet: owners, managers and operators",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"One row per company that Ukraine's Defence Intelligence (GUR) "
            f"names as a ship owner, commercial manager or safety manager of a "
            f"shadow-fleet vessel, on its [War and Sanctions]"
            f"(https://war-sanctions.gur.gov.ua/en/transport/ships) portal. "
            f"{p['n']} companies in {p['countries']} countries. {p['owners']} "
            f"rows carry an owner role, {p['commercial']} a commercial-manager "
            f"role, and {p['safety']} a safety-manager role; a company can "
            f"hold more than one. The table is **derived**: GUR publishes no "
            f"company list of its own. Every company comes from the "
            f"ship_owner, commercial_manager and safety_manager fields on "
            f"vessel detail pages. This table carries no geometry: GUR "
            f"publishes a country for a company, not a position. The vessels "
            f"behind the counts are in [{mc.coll_path('gur-vessels')}]"
            f"({rel('gur-vessels')})."
        ),
        keywords=["shadow fleet", "sanctions", "companies", "ship owners",
                  "Russia", "Ukraine", "GUR", "maritime", mc.license_keyword(CID)],
        bbox=WORLD_BBOX,
        temporal=(mc.now_iso(), None),
        row_count=p["n"],
        columns=gc.COLUMNS[TABLE],
        data_path=built["path"],
        data_title=f"GUR companies ({p['n']} rows)",
        # Styles and tiles follow a style-plan checkpoint with the maintainer,
        # which has not happened yet (BUILDER_BRIEF "Styles"). This table has
        # no geometry to style in any case.
        pmtiles_path=None,
        pmtiles_title=None,
        styles=[],
        primary_geometry=None,
    )

    body = f"""## What a row is

{gc.TABLE_SUMMARY[TABLE]}

## Coverage

| Measure | Value |
|---|---|
| Companies | {p['n']} |
| Countries | {p['countries']} |
| With an owner role | {p['owners']} |
| With a commercial-manager role | {p['commercial']} |
| With a safety-manager role | {p['safety']} |
| Vessels per company | {p['min_vessels']} to {p['max_vessels']}, mean {p['avg_vessels']} |

Countries with the most companies: {top_md}.

Companies linked to the most vessels:

| Company | Country | Vessels |
|---|---|---|
{busiest_md}

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **The table is derived.** GUR publishes no standalone companies list.
  The builder reads every vessel detail page and collects the owner,
  commercial-manager and safety-manager blocks from it. A company that no
  vessel's page names does not appear.
- **No geometry.** GUR gives a company's country, not a position. This
  collection carries no map and no `geometry` column. Join to
  `gur-vessels` and style the vessel's own position instead.
- **`vessel_count` counts listed vessels, not role assignments.** A
  company with one role on three vessels and a second role on two of the
  same three vessels still counts three.
- **A company can hold more than one role.** `roles` is a JSON array, and
  `owners` plus `commercial` plus `safety` in the Coverage table can
  exceed the row count.

## What this must not be used for

Do not use this collection to target anything or anyone. It records a
sanctions designation published by a state intelligence service. This
catalog has not verified any company name, country, role or vessel link.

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
    vessels = f"{mc.PUBLIC_BASE}/{mc.coll_path('gur-vessels')}/gur-vessels.parquet"
    agents = f"""# gur-companies

## Keys

- `company_imo` is GUR's own company IMO id and the primary key.
- `vessel_imos` holds the IMO numbers of every linked vessel as a JSON
  array of strings, stored as text.

## No geometry

This collection carries no `geometry` column and no map. GUR publishes a
country for a company, not a position, so there is nothing to tile or
style here. Join to `gur-vessels` and use the vessel's own position for
anything that needs a map.

## Quirks that change a query

- `roles` and `vessel_imos` are JSON arrays stored as text, not a DuckDB
  LIST. Unnest them with `regexp_extract_all`, shown below, rather than
  `len()`, which returns the character count of the text, not the number
  of elements.
- `vessel_count` can be smaller than the number of rows a naive unnest of
  `vessel_imos` across the table would produce, because one vessel can
  name the same company in more than one role.
- There is no date column. GUR gives no date for when a company was
  recorded as an owner or manager.

## Recipes

Every query below was run against the published file at build time.

Reproduce every number in the README:

```sql
SELECT count(*) AS companies,
       count(DISTINCT country) AS countries,
       sum(CASE WHEN roles LIKE '%"owner"%' THEN 1 ELSE 0 END) AS owners,
       sum(CASE WHEN roles LIKE '%"commercial_manager"%' THEN 1 ELSE 0 END) AS commercial,
       sum(CASE WHEN roles LIKE '%"safety_manager"%' THEN 1 ELSE 0 END) AS safety,
       min(vessel_count) AS min_vessels,
       max(vessel_count) AS max_vessels,
       round(avg(vessel_count), 1) AS mean_vessels
FROM read_parquet('{data}');
```

Join this collection to another collection in this catalog. This table
has no geometry, so the join runs on IMO, not on space: unnest
`vessel_imos` and match it to `gur-vessels.imo`.

```sql
SELECT c.name AS company, c.country, v.name AS vessel, v.imo, v.vessel_type
FROM read_parquet('{data}') c,
     UNNEST(regexp_extract_all(c.vessel_imos, '\\d{{7}}')) AS t(imo)
JOIN read_parquet('{vessels}') v ON v.imo = t.imo
ORDER BY c.name, v.name
LIMIT 20;
```

Companies with both an owner role and a commercial-manager role:

```sql
SELECT name, country, vessel_count
FROM read_parquet('{data}')
WHERE roles LIKE '%"owner"%' AND roles LIKE '%"commercial_manager"%'
ORDER BY vessel_count DESC, name
LIMIT 20;
```
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

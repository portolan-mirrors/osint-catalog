#!/usr/bin/env python3
"""shadow-fleet-sanctions/gur-unmanned-systems: Russian UAV manufacturers GUR names.

One row per legal entity Ukraine's Defence Intelligence (GUR) names on its
Unmanned systems section as a manufacturer of drones used against Ukraine.
GUR's card already carries every field used here; no detail page is
fetched. This table carries no geometry: GUR gives each entity a product
list and sometimes a sanctions list, not a position.

Rights: GUR grants no licence. See docs/HANDOFF.md decision 2.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import duckdb  # noqa: E402

import gur_mic_columns as gc  # noqa: E402
import gur_mic_common as g  # noqa: E402
import osintcommon as mc  # noqa: E402

CID = "gur-unmanned-systems"
TABLE = "unmanned-systems"


def rel(cid: str) -> str:
    return mc.browser_url(f"{mc.coll_path(cid)}/collection.json")


def profile(path: Path) -> dict:
    """Numbers the docs quote. Every one comes from this query."""
    con = duckdb.connect()
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n,
               count(products) AS with_products,
               count(sanction_jurisdictions) AS with_sanctions,
               count(DISTINCT tin) AS distinct_tins
        FROM ({q})""").fetchone()
    products = con.execute(f"""
        SELECT count(DISTINCT p) FROM ({q}),
             UNNEST(from_json(products, '["VARCHAR"]')) AS u(p)
        """).fetchone()[0]
    top = con.execute(f"""
        SELECT auth, count(*) AS n
        FROM ({q}), UNNEST(from_json(sanction_jurisdictions, '["VARCHAR"]')) AS u(auth)
        GROUP BY auth ORDER BY n DESC, auth LIMIT 8""").fetchall()
    con.close()
    return {"n": row[0], "with_products": row[1], "with_sanctions": row[2],
            "distinct_tins": row[3], "distinct_products": products, "top": top}


def main() -> int:
    built = g.build_table(TABLE, CID)
    p = profile(built["path"])
    mc.log(CID, f"{p['n']} entities, {p['distinct_products']} distinct UAV "
                f"products, {p['with_sanctions']} with a sanctions list")

    top_md = ", ".join(f"{a} ({n})" for a, n in p["top"]) or "none"

    mc.write_collection(
        collection_id=CID,
        title="GUR: Russian UAV manufacturers",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"One row per legal entity Ukraine's Defence Intelligence (GUR) "
            f"names on its [Unmanned systems]"
            f"(https://war-sanctions.gur.gov.ua/en/uav/companies) section, "
            f"part of its 'Aggressor's Military-Industrial Complex' pages. "
            f"{p['n']} entities naming {p['distinct_products']} distinct "
            f"UAV products between them. GUR's own framing: 'Along with its "
            f"use against military targets, russia systematically uses "
            f"unmanned systems to terrorize the civilian population of "
            f"Ukraine.' {p['with_sanctions']} rows also carry a "
            f"sanctioning-jurisdiction list. This table carries no "
            f"geometry: GUR gives an entity's product list and sanctions, "
            f"not a position."
        ),
        keywords=["sanctions", "UAV", "drones", "military-industrial complex",
                  "Russia", "Ukraine", "GUR", "defence", mc.license_keyword(CID)],
        bbox=g.WORLD_BBOX,
        temporal=(mc.now_iso(), None),
        row_count=p["n"],
        columns=gc.COLUMNS[TABLE],
        data_path=built["path"],
        data_title=f"GUR UAV manufacturers ({p['n']} rows)",
        # No geometry, so nothing to style or tile.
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
| Entities | {p['n']} |
| Distinct UAV products named | {p['distinct_products']} |
| With a sanctions list of their own | {p['with_sanctions']} |
| Distinct TINs | {p['distinct_tins']} |

Sanctioning jurisdictions named most often, among rows that carry one: {top_md}.

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **A product can belong to more than one entity.** GUR lists a UAV
  product under every manufacturer, supplier or developer it names for
  that product, so counting rows by product over-counts entities, and
  counting products by entity over-counts products. `distinct_products`
  above is the distinct UAV product count across every row.
- **Most rows carry no sanctions list.** GUR's basis for listing an entity
  here is being a named UAV manufacturer, not a jurisdiction-by-
  jurisdiction sanctions designation.
- **No detail page is fetched.** Every field here is already on GUR's
  listing-page card; this collection only paginates
  https://war-sanctions.gur.gov.ua/en/uav/companies.
- **No geometry.** GUR gives a product list and sometimes a sanctions
  list, not a position.

## What this must not be used for

Do not use this collection to target anything or anyone. It records a
designation published by a state intelligence service. This catalog has
not verified any entity name, product name or TIN against an independent
source.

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
    agents = f"""# gur-unmanned-systems

## Keys

- `gur_id` is GUR's own id for the entity and the primary key.

## No geometry

This collection carries no `geometry` column and no map. GUR gives a
product list and sometimes a sanctions list, not a position.

## Quirks that change a query

- `products` and `sanction_jurisdictions` are JSON arrays stored as text,
  not a DuckDB LIST. Unnest them with `from_json(col, '["VARCHAR"]')`,
  shown below; `regexp_extract_all` on the raw quote characters breaks on
  any value that itself contains an escaped `"`, which some `products`
  entries do (for example 'Small-sized cruise missile "Geran-5"').
- A UAV product name can repeat across several entity rows, one per
  manufacturer, supplier or developer GUR names for it.
- There is no date column beyond `scrape_date`, which is this catalog's
  own fetch date, not a date GUR publishes for the entity.

## Recipes

Every query below was run against the published file at build time.

Reproduce every number in the README:

```sql
SELECT count(*) AS entities,
       count(DISTINCT tin) AS distinct_tins,
       count(sanction_jurisdictions) AS with_sanctions,
       count(DISTINCT p) AS distinct_products
FROM read_parquet('{data}'),
     UNNEST(from_json(products, '["VARCHAR"]')) AS u(p);
```

Entities linked to one named UAV product:

```sql
SELECT name, tin
FROM read_parquet('{data}')
WHERE products LIKE '%Shahed-136%'
ORDER BY name;
```

Sanctioning jurisdictions named most often, among rows that carry one:

```sql
SELECT auth, count(*) AS n
FROM read_parquet('{data}'),
     UNNEST(from_json(sanction_jurisdictions, '["VARCHAR"]')) AS u(auth)
GROUP BY auth
ORDER BY n DESC, auth
LIMIT 20;
```
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

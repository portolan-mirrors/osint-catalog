#!/usr/bin/env python3
"""shadow-fleet-sanctions/gur-rostec: entities GUR links to the Rostec
state defence conglomerate.

One row per legal entity GUR lists on its Rostec section, a sanctions
designation naming an entity's place in Russia's state-owned Rostec
arms-production holding, not a tanker, port, company or master. GUR's
card already carries every field used here; no detail page is fetched.
This table carries no geometry: GUR gives each entity a description and a
sanctions list, not a position.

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

CID = "gur-rostec"
TABLE = "rostec"


def rel(cid: str) -> str:
    return mc.browser_url(f"{mc.coll_path(cid)}/collection.json")


def profile(path: Path) -> dict:
    """Numbers the docs quote. Every one comes from this query."""
    con = duckdb.connect()
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n,
               count(sanctions) AS with_sanctions,
               count(description) AS with_description,
               count(registration_number) AS with_reg_number,
               count(tin) AS with_tin
        FROM ({q})""").fetchone()
    top = con.execute(f"""
        SELECT auth, count(*) AS n
        FROM ({q}), UNNEST(from_json(sanctions, '["VARCHAR"]')) AS u(auth)
        GROUP BY auth ORDER BY n DESC, auth LIMIT 8""").fetchall()
    con.close()
    return {"n": row[0], "with_sanctions": row[1], "with_description": row[2],
            "with_reg_number": row[3], "with_tin": row[4], "top": top}


def main() -> int:
    built = g.build_table(TABLE, CID)
    p = profile(built["path"])
    mc.log(CID, f"{p['n']} entities, {p['with_sanctions']} with a sanctions "
                f"list, {p['with_description']} with description text")

    top_md = ", ".join(f"{a} ({n})" for a, n in p["top"]) or "none"

    mc.write_collection(
        collection_id=CID,
        title="GUR: Rostec-linked entities",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"One row per legal entity Ukraine's Defence Intelligence (GUR) "
            f"lists on its [Rostec]"
            f"(https://war-sanctions.gur.gov.ua/en/rostec) section, part of "
            f"its 'Aggressor's Military-Industrial Complex' pages. {p['n']} "
            f"entities. GUR links every one to Russia's state-owned Rostec "
            f"conglomerate, which the portal says manages enterprises "
            f"producing more than half of Russia's weapons and military "
            f"equipment; a row here is that affiliation, not a separate "
            f"sanctions designation. {p['with_sanctions']} rows also carry "
            f"a sanctioning-jurisdiction list of their own. This table "
            f"carries no geometry: GUR gives an entity's registration "
            f"number and a description, not a position."
        ),
        keywords=["sanctions", "Rostec", "military-industrial complex",
                  "Russia", "Ukraine", "GUR", "defence", mc.license_keyword(CID)],
        bbox=g.WORLD_BBOX,
        temporal=(mc.now_iso(), None),
        row_count=p["n"],
        columns=gc.COLUMNS[TABLE],
        data_path=built["path"],
        data_title=f"GUR Rostec-linked entities ({p['n']} rows)",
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
| With a registration number | {p['with_reg_number']} |
| With a TIN | {p['with_tin']} |
| With a sanctions list of their own | {p['with_sanctions']} |
| With description text | {p['with_description']} |

Sanctioning jurisdictions named most often, among rows that carry one: {top_md}.

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **Affiliation, not a separate sanctions list.** Most rows carry no
  `sanctions` value: GUR's basis for listing an entity here is its place
  in the Rostec holding structure, read from the entity's own description
  text, not a jurisdiction-by-jurisdiction sanctions designation like
  `gur-vessels` carries.
- **`registration_number` and `tin` are split from one GUR field.** GUR's
  card sometimes labels this combined pair "Registration Number / TIN",
  sometimes gives one half alone as "Registration Number" or "TIN". A row
  with only one half null for the other.
- **No detail page is fetched.** Every field here is already on GUR's
  listing-page card; this collection only paginates
  https://war-sanctions.gur.gov.ua/en/rostec.
- **No geometry.** GUR gives a description and sometimes a sanctions list,
  not a position.

## What this must not be used for

Do not use this collection to target anything or anyone. It records a
sanctions designation published by a state intelligence service. This
catalog has not verified any entity name, registration number or
description against an independent source.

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
    agents = f"""# gur-rostec

## Keys

- `gur_id` is GUR's own id for the entity and the primary key.

## No geometry

This collection carries no `geometry` column and no map. GUR gives an
entity's registration details and a description, not a position.

## Quirks that change a query

- `sanctions` and `description` are JSON arrays stored as text, not a
  DuckDB LIST. Unnest them with `from_json(col, '["VARCHAR"]')`, shown
  below; `regexp_extract_all` on the raw quote characters breaks on any
  value that itself contains an escaped `"`, which some `description`
  text does.
- Most rows carry a null `sanctions`: GUR's basis for listing an entity
  here is Rostec affiliation, not a per-jurisdiction sanctions list.
- There is no date column beyond `scrape_date`, which is this catalog's
  own fetch date, not a date GUR publishes for the entity.

## Recipes

Every query below was run against the published file at build time.

Reproduce every number in the README:

```sql
SELECT count(*) AS entities,
       count(registration_number) AS with_reg_number,
       count(tin) AS with_tin,
       count(sanctions) AS with_sanctions,
       count(description) AS with_description
FROM read_parquet('{data}');
```

Sanctioning jurisdictions named most often, among rows that carry one:

```sql
SELECT auth, count(*) AS n
FROM read_parquet('{data}'),
     UNNEST(from_json(sanctions, '["VARCHAR"]')) AS u(auth)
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

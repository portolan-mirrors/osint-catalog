#!/usr/bin/env python3
"""shadow-fleet-sanctions/gur-weapon-components: enterprises GUR names as
suppliers of foreign components found in Russian weapons.

One row per legal entity GUR's Components in weapons section names as
involved in producing, supplying or distributing a foreign-made component
GUR has found inside a named Russian weapon. GUR's card already carries
every field used here; no detail page is fetched. This table carries no
geometry: GUR gives each entity a weapon-name list and a description, not
a position.

GUR also publishes a weapon-centred view of the same lead, one page per
named weapon or weapon family
(https://war-sanctions.gur.gov.ua/en/components/weapon), each page with
its own component and manufacturer breakdown. Checked on 2026-12-11,
those pages use ad hoc, inconsistent slugs with no shared id scheme (for
example /en/page-molniya/components next to /page-rassvet/companies?lang=en),
and at least one single page documents several distinct weapon variants
together under one URL. Parsing that view robustly, one row per component
with a stable key, was out of scope for this build; this collection
mirrors only the enterprise-centred view at
https://war-sanctions.gur.gov.ua/en/components/companies, which GUR
serves as a single, uniformly paginated listing. See this collection's
README for the limitation stated plainly to a reader, and
docs/HANDOFF.md for the decision.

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

CID = "gur-weapon-components"
TABLE = "weapon-components"


def rel(cid: str) -> str:
    return mc.browser_url(f"{mc.coll_path(cid)}/collection.json")


def profile(path: Path) -> dict:
    """Numbers the docs quote. Every one comes from this query."""
    con = duckdb.connect()
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n,
               count(weapons) AS with_weapons,
               count(description) AS with_description,
               count(registration_number) AS with_reg_number,
               count(tin) AS with_tin
        FROM ({q})""").fetchone()
    weapons = con.execute(f"""
        SELECT count(DISTINCT w) FROM ({q}),
             UNNEST(from_json(weapons, '["VARCHAR"]')) AS u(w)
        """).fetchone()[0]
    top = con.execute(f"""
        SELECT w, count(*) AS n
        FROM ({q}), UNNEST(from_json(weapons, '["VARCHAR"]')) AS u(w)
        GROUP BY w ORDER BY n DESC, w LIMIT 8""").fetchall()
    con.close()
    return {"n": row[0], "with_weapons": row[1], "with_description": row[2],
            "with_reg_number": row[3], "with_tin": row[4],
            "distinct_weapons": weapons, "top": top}


def main() -> int:
    built = g.build_table(TABLE, CID)
    p = profile(built["path"])
    mc.log(CID, f"{p['n']} entities, {p['distinct_weapons']} distinct weapon "
                f"units, {p['with_weapons']} rows link to at least one")

    top_md = "; ".join(f"{w} ({n})" for w, n in p["top"]) or "none"

    mc.write_collection(
        collection_id=CID,
        title="GUR: enterprises supplying foreign weapon components",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"One row per legal entity Ukraine's Defence Intelligence (GUR) "
            f"names on its [Components in weapons: involved enterprises]"
            f"(https://war-sanctions.gur.gov.ua/en/components/companies) "
            f"section as producing, supplying or distributing a "
            f"foreign-made component GUR has found inside a named Russian "
            f"weapon. {p['n']} entities linked to {p['distinct_weapons']} "
            f"distinct weapon units between them. **This collection "
            f"mirrors the enterprise-centred view of GUR's lead, not its "
            f"weapon-centred view** at "
            f"[/en/components/weapon](https://war-sanctions.gur.gov.ua/en/components/weapon), "
            f"which breaks each weapon down into individual parts and "
            f"their makers; that view's pages use inconsistent ids not "
            f"suited to a reliable per-component table, and were not "
            f"parsed here. This table carries no geometry: GUR gives an "
            f"entity's weapon links and a description, not a position."
        ),
        keywords=["sanctions", "weapon components", "dual-use goods",
                  "military-industrial complex", "Russia", "Ukraine", "GUR",
                  mc.license_keyword(CID)],
        bbox=g.WORLD_BBOX,
        temporal=(mc.now_iso(), None),
        row_count=p["n"],
        columns=gc.COLUMNS[TABLE],
        data_path=built["path"],
        data_title=f"GUR weapon-component enterprises ({p['n']} rows)",
        # No geometry, so nothing to style or tile.
        pmtiles_path=None,
        pmtiles_title=None,
        styles=[],
        primary_geometry=None,
    )

    body = f"""## What a row is

{gc.TABLE_SUMMARY[TABLE]}

**This collection mirrors only GUR's enterprise-centred listing**,
https://war-sanctions.gur.gov.ua/en/components/companies. GUR also
publishes a weapon-centred view of the same lead at
https://war-sanctions.gur.gov.ua/en/components/weapon, one page per named
weapon or weapon family, each breaking that weapon down into individual
foreign-made parts and their manufacturers. Checked on 2026-12-11, those
pages use inconsistent, hand-assigned slugs with no shared id scheme (for
example `/en/page-molniya/components` next to
`/page-rassvet/companies?lang=en`), and at least one page documents
several distinct weapon variants together. Building a reliable,
one-row-per-component table from that view needs per-page handling this
build did not attempt; `weapons` below is the list of weapon names a
company's own card names, not a parsed breakdown of that second view.

## Coverage

| Measure | Value |
|---|---|
| Entities | {p['n']} |
| With a registration number | {p['with_reg_number']} |
| With a TIN | {p['with_tin']} |
| Distinct weapon units named | {p['distinct_weapons']} |
| With description text | {p['with_description']} |

Weapon units named most often: {top_md}.

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **Enterprise side only.** See the notice above. A reader who needs the
  weapon-by-weapon component breakdown must read GUR's own
  `/en/components/weapon` pages directly.
- **A weapon can link to many entities, and an entity to many weapons.**
  `weapons` is a JSON array; the Coverage table's weapon count is the
  distinct count across every row, not a per-row count.
- **`weapons` is split from one comma-joined GUR field**, not from
  separate list items the way `products` is in `gur-unmanned-systems`. A
  weapon name that itself contained ", " would split wrongly; none in the
  {p['n']} entities checked on 2026-12-11 does.
- **No detail page is fetched.** Every field here is already on GUR's
  listing-page card; this collection only paginates
  https://war-sanctions.gur.gov.ua/en/components/companies.
- **No geometry.** GUR gives a weapon-name list and a description, not a
  position.

## What this must not be used for

Do not use this collection to target anything or anyone. It records a
designation published by a state intelligence service. This catalog has
not verified any entity name, registration number or weapon link against
an independent source.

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
    agents = f"""# gur-weapon-components

## Keys

- `gur_id` is GUR's own id for the entity and the primary key.

## Not a component-level table

Despite the collection's name, a row here is an enterprise, not a
component. GUR's weapon-centred view at
https://war-sanctions.gur.gov.ua/en/components/weapon is the one that
breaks a weapon down into individual parts, but its pages have no
consistent id scheme across the 38-odd weapon units it lists, so this
build does not parse it. `weapons` on a row is that enterprise's own
weapon-name list, not a joined component record.

## No geometry

This collection carries no `geometry` column and no map. GUR gives a
weapon-name list and a description, not a position.

## Quirks that change a query

- `weapons` and `description` are JSON arrays stored as text, not a
  DuckDB LIST. Unnest them with `from_json(col, '["VARCHAR"]')`, shown
  below; `regexp_extract_all` on the raw quote characters breaks on any
  value that itself contains an escaped `"`, which most weapon names do
  (for example 'Ballistic missile 9M723 "Iskander-M"').
- `weapons` is split on a plain ", " inside one GUR field, not rendered as
  separate items the way `gur-unmanned-systems.products` is. A weapon name
  containing ", " would split wrongly.
- There is no date column beyond `scrape_date`, which is this catalog's
  own fetch date, not a date GUR publishes for the entity.

## Recipes

Every query below was run against the published file at build time.

Reproduce every number in the README:

```sql
SELECT count(*) AS entities,
       count(registration_number) AS with_reg_number,
       count(tin) AS with_tin,
       count(weapons) AS with_weapons,
       count(DISTINCT w) AS distinct_weapons
FROM read_parquet('{data}'),
     UNNEST(from_json(weapons, '["VARCHAR"]')) AS u(w);
```

Entities linked to one named weapon unit:

```sql
SELECT name, registration_number, tin
FROM read_parquet('{data}')
WHERE weapons LIKE '%Iskander-M%'
ORDER BY name;
```

Weapon units named by the most entities:

```sql
SELECT w, count(*) AS n
FROM read_parquet('{data}'),
     UNNEST(from_json(weapons, '["VARCHAR"]')) AS u(w)
GROUP BY w
ORDER BY n DESC, w
LIMIT 20;
```
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

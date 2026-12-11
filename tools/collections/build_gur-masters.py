#!/usr/bin/env python3
"""shadow-fleet-sanctions/gur-masters: ship masters GUR names on its captains listing.

One row per ship master GUR names on its captains listing, linked to the
vessel GUR says that master commands. This catalog drops `dob` (date and
place of birth) and `tin` (tax identification number) before a row ever
reaches staging, per docs/HANDOFF.md decision 2 and AGENTS.md "Personal
data and safety": the sanctions designation GUR publishes needs the
master's name, citizenship and vessel link, not a birth date or a tax id.
`gur_common.MASTER_DROP` does the dropping.

This table carries no geometry: GUR gives a master's citizenship and
commanded vessel, not a position.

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

CID = "gur-masters"
TABLE = "masters"

# A non-spatial collection still needs a STAC spatial extent. The whole
# world is the honest answer; there is no geometry to compute a tighter one
# from (see maritime-data-catalog's build_mmsi-mid-flag-states.py for the
# same convention).
WORLD_BBOX = [-180.0, -90.0, 180.0, 90.0]


def rel(cid: str) -> str:
    return mc.browser_url(f"{mc.coll_path(cid)}/collection.json")


def profile(path: Path) -> dict:
    """Numbers the docs quote. Every one comes from this query.

    No name appears in any query result kept by this builder: only
    aggregate counts and citizenship values, never a master's own name.
    """
    con = duckdb.connect()
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n,
               count(DISTINCT citizenship) AS citizenships,
               count(vessel_gur_id) AS with_vessel_link,
               count(DISTINCT vessel_gur_id) AS distinct_vessels
        FROM ({q})""").fetchone()
    top = con.execute(f"""
        SELECT citizenship, count(*) AS n FROM ({q})
        WHERE citizenship IS NOT NULL GROUP BY citizenship
        ORDER BY n DESC, citizenship LIMIT 8""").fetchall()
    con.close()
    return {"n": row[0], "citizenships": row[1], "with_vessel_link": row[2],
            "distinct_vessels": row[3], "top": top}


def main() -> int:
    for dropped in g.MASTER_DROP:
        assert dropped not in {c["name"] for c in gc.COLUMNS[TABLE]}, (
            f"{dropped} must never be a gur-masters column; see "
            f"docs/HANDOFF.md decision 2")

    built = g.build_table(TABLE, CID)
    p = profile(built["path"])
    mc.log(CID, f"{p['n']} masters, {p['citizenships']} citizenships, "
                f"{p['with_vessel_link']} with a vessel link")

    pct_linked = round(100 * p["with_vessel_link"] / p["n"], 1) if p["n"] else 0
    top_md = ", ".join(f"{c} ({n})" for c, n in p["top"])

    mc.write_collection(
        collection_id=CID,
        title="GUR shadow fleet: ship masters",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"One row per ship master that Ukraine's Defence Intelligence "
            f"(GUR) names on its [captains listing]"
            f"(https://war-sanctions.gur.gov.ua/en/transport/captains), "
            f"linked to the vessel GUR says that master commands. "
            f"{p['n']} masters from {p['citizenships']} citizenships. "
            f"{p['with_vessel_link']} rows ({pct_linked}%) carry a matched "
            f"vessel link, covering {p['distinct_vessels']} distinct "
            f"vessels. **This catalog drops two fields GUR publishes: date "
            f"and place of birth, and a tax identification number.** Both "
            f"identify a living person more precisely than a sanctions "
            f"designation needs; see docs/HANDOFF.md decision 2. This "
            f"table keeps the master's name, citizenship and vessel link, "
            f"which GUR publishes as the designation itself. It carries no "
            f"geometry: GUR gives a master's citizenship, not a position. "
            f"The vessels these masters command are in "
            f"[{mc.coll_path('gur-vessels')}]({rel('gur-vessels')})."
        ),
        keywords=["shadow fleet", "sanctions", "ship masters", "captains",
                  "Russia", "Ukraine", "GUR", "maritime", mc.license_keyword(CID)],
        bbox=WORLD_BBOX,
        temporal=(mc.now_iso(), None),
        row_count=p["n"],
        columns=gc.COLUMNS[TABLE],
        data_path=built["path"],
        data_title=f"GUR masters ({p['n']} rows)",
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
| Masters | {p['n']} |
| Distinct citizenships | {p['citizenships']} |
| With a matched vessel link | {p['with_vessel_link']} ({pct_linked}%) |
| Distinct vessels commanded | {p['distinct_vessels']} |

Citizenships with the most masters: {top_md}.

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **`dob` and `tin` are not in this table, and never will be.** GUR's
  captains listing publishes a master's date and place of birth and a tax
  identification number alongside the fields this catalog keeps.
  `docs/HANDOFF.md` decision 2 and `AGENTS.md` "Personal data and safety"
  require dropping both: a sanctions designation needs the name,
  citizenship and vessel link, not a birth date or a tax id.
  `gur_common.MASTER_DROP` removes both fields before a row reaches
  staging or the catalog.
- **`vessel_gur_id` is matched from a nearby link, not a structured
  field.** GUR's captains listing shows a master's card next to a link to
  the vessel's own page. A master whose card has no such link keeps a
  null `vessel_gur_id`.
- **Every row shares one `source_url`.** GUR gives masters no individual
  detail page: every row's `source_url` is the one captains listing page.
- **There is no date column.** GUR does not say when a master was
  recorded as commanding a vessel.

## What this must not be used for

Do not use this collection to target, locate or harass any person. It
names living people linked to a vessel-sanctions designation that
Ukraine's state intelligence service publishes. This catalog has not
verified any name, citizenship or vessel link against an independent
source. Positions in `gur-vessels` and `gur-port-visits` are the vessel's
recorded port calls, not a person's location.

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
    agents = f"""# gur-masters

## Keys

- No column is a reliable primary key on its own; GUR's captains listing
  gives a master no id of its own. Treat (`name`, `vessel_gur_id`) as the
  working key for a single run of this catalog.
- `vessel_gur_id` joins to `gur-vessels.gur_id`.

## No geometry

This collection carries no `geometry` column and no map. GUR gives a
master's citizenship and commanded vessel, not a position, so there is
nothing to tile or style here. Join to `gur-vessels` or
`gur-port-visits` and use the vessel's own position for anything that
needs a map.

## Personal data

`dob` and `tin` are absent from this table by design, and must stay
absent. See `docs/HANDOFF.md` decision 2 and `AGENTS.md` "Personal data
and safety". Do not add either field back, and do not add a column that
would let a reader locate a named master more precisely than GUR's own
listing does.

## Quirks that change a query

- There is no date column anywhere in this table.
- `vessel_gur_id` can be null when GUR's listing carries no nearby vessel
  link for a master's card. Filter it out before joining.
- This table has no geometry, so it cannot be joined spatially. Join by
  `vessel_gur_id` instead.

## Recipes

Every query below was run against the published file at build time.

Reproduce every number in the README:

```sql
SELECT count(*) AS masters,
       count(DISTINCT citizenship) AS citizenships,
       count(vessel_gur_id) AS with_vessel_link,
       count(DISTINCT vessel_gur_id) AS distinct_vessels
FROM read_parquet('{data}');
```

Join this collection to another collection in this catalog. This table
has no geometry, so the join runs on the vessel's GUR id, not on space:

```sql
SELECT m.citizenship, v.name AS vessel, v.imo, v.vessel_type, v.flag_current
FROM read_parquet('{data}') m
JOIN read_parquet('{vessels}') v ON v.gur_id = m.vessel_gur_id
ORDER BY v.name
LIMIT 20;
```

Citizenships with the most masters:

```sql
SELECT citizenship, count(*) AS n
FROM read_parquet('{data}')
WHERE citizenship IS NOT NULL
GROUP BY citizenship
ORDER BY n DESC, citizenship
LIMIT 20;
```
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

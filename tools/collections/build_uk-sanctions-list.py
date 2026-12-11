#!/usr/bin/env python3
"""shadow-fleet-sanctions/uk-sanctions-list: UK Sanctions List ships.

One row per ship on the UK Sanctions List (FCDO), the single current
source for all UK sanctions designations since the old OFSI Consolidated
List closed on 2026-01-28. The CSV export lists individuals, entities and
ships together, with one row per name (a primary name plus one row per
alias); this builder keeps only `Designation Type = 'Ship'` rows and
collapses the alias rows into one row per ship.

Rights: Open Government Licence v3.0, plus Crown copyright. See the
license_note on this collection's registry entry.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import duckdb  # noqa: E402

import osintcommon as mc  # noqa: E402
import sanctions_common as sc  # noqa: E402

CID = "uk-sanctions-list"
WORLD_BBOX = [-180.0, -90.0, 180.0, 90.0]


def rel(cid: str) -> str:
    return mc.browser_url(f"{mc.coll_path(cid)}/collection.json")


def download() -> Path:
    url = mc.entry(CID)["source_assets"][0]["href"]
    assert mc.entry(CID)["source_assets"][0]["key"] == "uk_csv"
    dest = mc.source_dir(CID) / "UK-Sanctions-List.csv"
    mc.download(url, dest, timeout=300)
    return dest


def build(csv_path: Path) -> dict:
    con = duckdb.connect()
    # Row 1 of the CSV is "Report Date: <date>", not a header; the real
    # header is row 2. The file carries exact-duplicate rows (confirmed
    # 2026-12-11: 652 across the whole file), so DISTINCT before grouping.
    con.execute(f"""
        CREATE TEMP TABLE raw AS
        SELECT DISTINCT * FROM read_csv('{csv_path}', skip=1, header=true, all_varchar=true)
        """)
    with csv_path.open(encoding="utf-8-sig") as fh:
        first_line = fh.readline()
    report_date = first_line.split(":", 1)[1].strip() if ":" in first_line else None

    out_dir = mc.publish_dir(CID)
    out_dir.mkdir(parents=True, exist_ok=True)
    final = out_dir / f"{CID}.parquet"

    # One row per Unique ID: the Primary Name row's own fields (shared
    # fields are identical across a ship's alias rows, confirmed against
    # the live file 2026-12-11), plus every non-primary Name 6 as aliases.
    # imo_raw is cleaned with sanctions_common.clean_imo below, not in SQL.
    df = con.execute("""
        SELECT
          "Unique ID" AS unique_id,
          max("OFSI Group ID") AS ofsi_group_id,
          max("UN Reference Number") AS un_reference_number,
          max(CASE WHEN lower("Name type") = 'primary name' THEN "Name 6" END) AS name,
          list(DISTINCT "Name 6") FILTER (lower("Name type") <> 'primary name') AS aliases,
          max("IMO number") AS imo_raw,
          max("Regime Name") AS regime_name,
          max("Designation source") AS designation_source,
          max("Sanctions Imposed") AS sanctions_imposed,
          max("Other Information") AS other_information,
          max("UK Statement of Reasons") AS uk_statement_of_reasons,
          max("Date Designated") AS date_designated,
          max("Last Updated") AS last_updated,
          max("Current owner/operator (s)") AS current_owner_operator,
          max("Previous owner/operator (s)") AS previous_owner_operator,
          max("Current believed flag of ship") AS current_flag,
          max("Previous flags") AS previous_flags,
          max("Type of ship") AS ship_type,
          try_cast(max("Tonnage of ship") AS BIGINT) AS tonnage,
          try_cast(max("Length of ship") AS DOUBLE) AS length_m,
          try_cast(max("Year Built") AS BIGINT) AS year_built
        FROM raw
        WHERE "Designation Type" = 'Ship'
        GROUP BY "Unique ID"
        """).fetchdf()
    con.close()

    df["imo"] = df.pop("imo_raw").map(sc.clean_imo)
    cols = list(df.columns)
    cols.insert(cols.index("regime_name"), cols.pop(cols.index("imo")))
    df = df[cols]
    # duckdb's fetchdf() gives `aliases` back as a numpy array (DuckDB
    # LIST), not a Python list, so sanctions_common.json_text's isinstance
    # check would skip it. Convert it to a plain list first.
    def _as_list(x):
        try:
            return list(x)
        except TypeError:  # None or pandas NA: no alias rows for this ship
            return []
    df["aliases"] = df["aliases"].apply(_as_list)
    df = sc.json_text(df, ["aliases"])
    df.to_parquet(final, index=False, compression="zstd")
    return {"path": final, "rows": len(df), "report_date": report_date}


def profile(path: Path) -> dict:
    con = duckdb.connect()
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n, count(imo) AS with_imo,
               count(DISTINCT imo) AS distinct_imo,
               count(DISTINCT regime_name) AS regimes
        FROM ({q})""").fetchone()
    top_regimes = con.execute(f"""
        SELECT regime_name, count(*) AS n FROM ({q})
        WHERE regime_name IS NOT NULL GROUP BY regime_name ORDER BY n DESC LIMIT 8
        """).fetchall()
    top_flags = con.execute(f"""
        SELECT current_flag, count(*) AS n FROM ({q})
        WHERE current_flag IS NOT NULL GROUP BY current_flag ORDER BY n DESC, current_flag LIMIT 8
        """).fetchall()
    con.close()
    overlap = sc.imo_overlap(path)
    return {"n": row[0], "with_imo": row[1], "distinct_imo": row[2],
            "regimes": row[3], "top_regimes": top_regimes,
            "top_flags": top_flags, **overlap}


def main() -> int:
    src = download()
    built = build(src)
    p = profile(built["path"])
    mc.log(CID, f"{p['n']} ships, {p['with_imo']} with an IMO, "
                f"{p['overlap_with_gur']} also in gur-vessels")

    regimes_md = ", ".join(f"{c} ({n})" for c, n in p["top_regimes"])
    flags_md = ", ".join(f"{c} ({n})" for c, n in p["top_flags"])

    mc.write_collection(
        collection_id=CID,
        title="UK Sanctions List: ships",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"One row per ship on the UK Sanctions List, published by the "
            f"UK Foreign, Commonwealth & Development Office (FCDO) and the "
            f"sole current source for UK sanctions designations since the "
            f"OFSI Consolidated List closed on 2026-01-28. {p['n']} ships "
            f"under {p['regimes']} sanctions regimes. {p['with_imo']} ships "
            f"carry an IMO number; {p['overlap_with_gur']} of those also "
            f"appear in [{mc.coll_path('gur-vessels')}]({rel('gur-vessels')}) "
            f"(which carries {p['gur_total_imo']} distinct IMOs in total). "
            f"This table carries no geometry: the list gives a ship's flag "
            f"and owner, not a position. Report date on the downloaded "
            f"file: {built['report_date']}."
        ),
        keywords=["sanctions", "UK", "FCDO", "ships", "vessels",
                  "shadow fleet", "maritime", mc.license_keyword(CID)],
        bbox=WORLD_BBOX,
        temporal=(mc.now_iso(), None),
        row_count=p["n"],
        columns=UK_COLUMNS,
        data_path=built["path"],
        data_title=f"UK Sanctions List ships ({p['n']} rows)",
        pmtiles_path=None,
        pmtiles_title=None,
        styles=[],
        primary_geometry=None,
    )

    body = f"""## What a row is

One row per ship on the UK Sanctions List with `Designation Type = Ship`.
The source CSV lists one row per name (a primary name plus one row per
alias) for every designated individual, entity and ship; this builder
keeps only the ship rows and collapses each ship's alias rows into one
row, with its other names kept in `aliases`.

## Coverage

| Measure | Value |
|---|---|
| Ships | {p['n']} |
| With an IMO number | {p['with_imo']} |
| Distinct IMOs | {p['distinct_imo']} |
| Sanctions regimes | {p['regimes']} |
| Also in `gur-vessels` (by IMO) | {p['overlap_with_gur']} of {p['gur_total_imo']} gur-vessels IMOs |

Regimes with the most designated ships: {regimes_md}.

Flags with the most designated ships: {flags_md}.

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **The IMO field is not a bare number.** Most values are `IMO` directly
  followed by 7 digits with no space (`IMO9562233`); a smaller group are
  a bare 7-digit number with no prefix at all. One ship on the live file
  (checked 2026-12-11) carries no IMO number at all and keeps a NULL
  `imo`.
- **The source file carries exact-duplicate rows.** 652 rows across the
  whole UK Sanctions List CSV, including some ship rows, are byte-for-byte
  identical to another row. The builder de-duplicates before grouping.
- **`sanctions_imposed` can repeat itself.** Some ships carry the same
  sanction description twice, pipe-separated, in the source's own field
  (`Shipping sanctions: ... | Shipping sanctions: ...`). That is kept as
  published, not collapsed.
- **`tonnage`, `length_m` and `year_built` are the one clean numeric
  group.** Every value for these three fields in the live file is plain
  digits; no comma thousands separators like OFAC's tonnage fields.
- **`name` is sometimes the IMO number, not a ship name.** 12 ships on
  the live file (checked 2026-12-11) carry a `Primary name` row whose
  `Name 6` text is literally `IMO <number>`. When that happens the ship's
  actual name, if the source lists one, is only in `aliases`.

## What this must not be used for

Do not use this collection to target anything or anyone. It records a
sanctions designation published by a UK government department. This
catalog has not verified any flag, owner or statement of reasons against
any other source.

## Licence

{mc.license_notice(CID)}

## Where to fix the data

Errors belong upstream, with the FCDO, through the contact route on
[the UK Sanctions List guidance page]"""
    body += (
        "(https://www.gov.uk/government/publications/the-uk-sanctions-list). "
        f"A conversion error in this collection belongs in "
        f"[an issue]({mc.REPO}/issues) on this repository.\n"
    )
    mc.write_readme(CID, body)

    data = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    gur_vessels = f"{mc.PUBLIC_BASE}/{mc.coll_path('gur-vessels')}/gur-vessels.parquet"
    agents = f"""# uk-sanctions-list

## Keys

- `unique_id` is the FCDO's own `Unique ID` and the primary key.
- `imo` is a bare 7-digit string, cleaned from the source's `IMO number`
  field by `tools/collections/sanctions_common.clean_imo`. It joins to
  `gur-vessels.imo` and to `ofac-sdn-vessels-aircraft.imo`.

## No geometry

This collection carries no `geometry` column and no map. The UK Sanctions
List gives a ship's flag and owner, not a position.

## Quirks that change a query

- `aliases` is a JSON array stored as text, not a DuckDB LIST. Use
  `from_json(aliases, '["VARCHAR"]')` to unnest it, shown below, not
  `len()`, which counts characters, not array elements.
- The source CSV's real header is its second line; the first is a
  `Report Date:` stamp. The builder reads it with `skip=1`.
- The source file carries exact-duplicate rows (652 across the whole
  file). Querying the raw CSV directly, rather than this published
  Parquet, needs a `SELECT DISTINCT` first.
- `imo` is cleaned from two different raw formats (`IMO9562233` with no
  space, and a bare 7-digit number). Do not assume the raw field always
  carries an `IMO` prefix.

## Recipes

Every query below was run against the published file at build time.

Reproduce every number in the README:

```sql
SELECT count(*) AS n, count(imo) AS with_imo,
       count(DISTINCT imo) AS distinct_imo,
       count(DISTINCT regime_name) AS regimes
FROM read_parquet('{data}');
```

Join this collection to `gur-vessels` on IMO, and count the overlap:

```sql
SELECT count(DISTINCT u.imo) AS uk_imos,
       count(DISTINCT CASE WHEN g.imo IS NOT NULL THEN u.imo END) AS also_in_gur
FROM read_parquet('{data}') u
LEFT JOIN read_parquet('{gur_vessels}') g ON g.imo = u.imo
WHERE u.imo IS NOT NULL;
```

Ships the UK lists that GUR also lists, with both sides' names:

```sql
SELECT u.name AS uk_name, u.current_flag, g.name AS gur_name, g.imo
FROM read_parquet('{data}') u
JOIN read_parquet('{gur_vessels}') g ON g.imo = u.imo
ORDER BY u.name
LIMIT 20;
```

Aliases unnested from the JSON array, for ships that have one:

```sql
SELECT u.name, alias
FROM read_parquet('{data}') u,
     UNNEST(from_json(u.aliases, '["VARCHAR"]')) AS t(alias)
ORDER BY u.name
LIMIT 20;
```
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


UK_COLUMNS = [
    {"name": "unique_id", "type": "varchar",
     "description": "The FCDO's own `Unique ID` for this ship. Primary key."},
    {"name": "ofsi_group_id", "type": "varchar",
     "description": ("An OFSI group identifier the source CSV carries for "
                      "some designations, linking related entries. Blank "
                      "for most ships; its exact meaning is not documented "
                      "on the source's format guide and is unverified "
                      "here.")},
    {"name": "un_reference_number", "type": "varchar",
     "description": ("The UN sanctions reference number, when this ship "
                      "is also designated by the UN. Present for very few "
                      "ships.")},
    {"name": "name", "type": "varchar",
     "description": "The ship's primary name, from the source's `Name 6` field."},
    {"name": "aliases", "type": "varchar",
     "description": ("Every other name the source lists for this ship "
                      "(from its `Alias` rows' own `Name 6` values), as a "
                      "JSON array of strings. Stored as text, not a "
                      "DuckDB LIST.")},
    {"name": "imo", "type": "varchar",
     "description": ("Derived. A bare 7-digit IMO number, cleaned from "
                      "the source's `IMO number` field by "
                      "`sanctions_common.clean_imo`. That field is most "
                      "often `IMO` immediately followed by 7 digits with "
                      "no space (`IMO9562233`), sometimes a bare 7-digit "
                      "number with no prefix. NULL for the one ship in "
                      "the live file with no IMO number at all. Join key "
                      "to `gur-vessels.imo` and "
                      "`ofac-sdn-vessels-aircraft.imo`.")},
    {"name": "regime_name", "type": "varchar",
     "description": ("The sanctions regulations this ship is designated "
                      "under, as the source's own `Regime Name` text "
                      "(for example 'The Russia (Sanctions) (EU Exit) "
                      "Regulations 2019').")},
    {"name": "designation_source", "type": "varchar",
     "description": ("Who designated this ship: `UK`, `UN`, or another "
                      "value the source's `Designation source` field "
                      "carries.")},
    {"name": "sanctions_imposed", "type": "varchar",
     "description": ("The sanctions measures in force on this ship, as "
                      "the source's own `Sanctions Imposed` text. Some "
                      "rows repeat the same measure twice, pipe-separated, "
                      "as the source itself publishes it.")},
    {"name": "other_information", "type": "varchar",
     "description": "Free text the source gives under `Other Information`."},
    {"name": "uk_statement_of_reasons", "type": "varchar",
     "description": ("The UK government's own stated reason for this "
                      "ship's designation, from the source's `UK "
                      "Statement of Reasons` field. Blank for ships "
                      "designated by the UN rather than the UK.")},
    {"name": "date_designated", "type": "varchar",
     "description": "The date this ship was designated, as the source's `Date Designated` text."},
    {"name": "last_updated", "type": "varchar",
     "description": "The date this ship's entry was last amended, as the source's `Last Updated` text."},
    {"name": "current_owner_operator", "type": "varchar",
     "description": ("The ship's current owner or operator, as the "
                      "source's `Current owner/operator (s)` text, not a "
                      "link to another row.")},
    {"name": "previous_owner_operator", "type": "varchar",
     "description": "A former owner or operator (source field `Previous owner/operator (s)`)."},
    {"name": "current_flag", "type": "varchar",
     "description": "The ship's current flag state (source field `Current believed flag of ship`)."},
    {"name": "previous_flags", "type": "varchar",
     "description": "A former flag state (source field `Previous flags`)."},
    {"name": "ship_type", "type": "varchar",
     "description": "Ship type as the source publishes it (field `Type of ship`), for example 'Oil Tanker'."},
    {"name": "tonnage", "type": "bigint",
     "description": ("Tonnage (source field `Tonnage of ship`). The "
                      "source does not state whether this is gross, net "
                      "or deadweight tonnage.")},
    {"name": "length_m", "type": "double",
     "description": "Length in metres (source field `Length of ship`)."},
    {"name": "year_built", "type": "bigint",
     "description": "Year built (source field `Year Built`)."},
]


if __name__ == "__main__":
    raise SystemExit(main())

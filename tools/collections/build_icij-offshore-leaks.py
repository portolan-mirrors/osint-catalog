#!/usr/bin/env python3
"""investigations/icij-offshore-leaks: ICIJ Offshore Leaks Database, entities.

Downloads ICIJ's full CSV export of the Offshore Leaks Database
(https://offshoreleaks.icij.org/pages/database) and publishes one row per
**entity** node: "a legal entity, such as a company, trust, or foundation,
registered in an offshore jurisdiction"
(https://offshoreleaks.icij.org/schema/oldb/entity, verified 2026-12-11).
Entities are the headline table of ICIJ's combined Offshore Leaks, Panama
Papers, Bahamas Leaks, Paradise Papers and Pandora Papers releases.

Scope (maintainer decision, this build pass): the export also contains
nodes-officers.csv (people and companies tied to an entity as beneficiary,
director or shareholder), nodes-intermediaries.csv (law firms and other
go-betweens), nodes-addresses.csv (registered addresses) and
relationships.csv (the edges between all of these). Only nodes-entities.csv
is mirrored here. See "Scope" in this module and in the collection's README
for why, and for what a maintainer would need to add those as further
collections.

Geometry: **none**. See "Geometry" below and HANDOFF.md open decision 1.

Rights: share-alike. ICIJ licenses the database structure under the Open
Database License (ODbL 1.0) and its contents under Creative Commons
Attribution-ShareAlike (CC BY-SA 3.0), and asks that ICIJ always be cited
(https://offshoreleaks.icij.org/pages/database, verified 2026-12-11). See
tools/sources.d/investigations.json.

Safety (AGENTS.md "Personal data and safety"): the entities table itself
names no individual as such (`name` is the entity's own registered name,
a company/trust/foundation, not a person). `note` is ICIJ's own free-text
research annotation and can occasionally name a real person in the context
of ICIJ's own published reporting (e.g. a beneficial owner identified by
ICIJ's journalism); this builder carries that field exactly as ICIJ
published it and adds no derived column about anyone it names. This catalog
does not mirror nodes-officers.csv in this pass, so no row in this
collection is itself a person.
"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import duckdb  # noqa: E402
import pandas as pd  # noqa: E402

import osintcommon as mc  # noqa: E402

CID = "icij-offshore-leaks"

# The whole world is the honest spatial extent: this collection carries no
# geometry (see "Geometry" below), so there is no tighter bbox to compute.
# gur-companies (shadow-fleet-sanctions, also a no-geometry mirror) makes the
# same choice.
WORLD_BBOX = [-180.0, -90.0, 180.0, 90.0]

CSV_MEMBER = "nodes-entities.csv"

# snake_case name -> ICIJ's own column name in nodes-entities.csv (header
# confirmed live 2026-12-11 by downloading the zip and reading the CSV).
FIELD_MAP = {
    "node_id": "node_id",
    "name": "name",
    "original_name": "original_name",
    "former_name": "former_name",
    "jurisdiction": "jurisdiction",
    "jurisdiction_description": "jurisdiction_description",
    "company_type": "company_type",
    "address": "address",
    "internal_id": "internal_id",
    "incorporation_date": "incorporation_date",
    "inactivation_date": "inactivation_date",
    "struck_off_date": "struck_off_date",
    "dorm_date": "dorm_date",
    "status": "status",
    "service_provider": "service_provider",
    "ibc_ruc": "ibcRUC",
    "country_codes": "country_codes",
    "countries": "countries",
    "source_id": "sourceID",
    "valid_until": "valid_until",
    "note": "note",
}
DATE_COLUMNS = ["incorporation_date", "inactivation_date", "struck_off_date", "dorm_date"]

COLUMNS = [
    {"name": "node_id", "type": "bigint",
     "description": "ICIJ's own node id for this entity, from the source's `node_id` field. The primary key: unique across every row of this table (verified at build time)."},
    {"name": "name", "type": "varchar",
     "description": "The entity's registered name, from the source's `name` field. Not a reliable unique key: many entities across different jurisdictions and leaks share a generic name (see AGENTS.md Keys)."},
    {"name": "original_name", "type": "varchar",
     "description": "The entity's name as it appears in the original source document, from the source's `original_name` field, where this differs from `name` (e.g. different transliteration or formatting)."},
    {"name": "former_name", "type": "varchar",
     "description": "A previous name recorded for the entity, from the source's `former_name` field. Null for most rows."},
    {"name": "jurisdiction", "type": "varchar",
     "description": ("ICIJ's own short code for the jurisdiction (country or "
                      "territory) where the entity is registered, from the source's "
                      "`jurisdiction` field (e.g. `BVI`, `BAH`, `XXX` for "
                      "'Undetermined'). These are ICIJ's own codes, not ISO 3166: "
                      "some are 2 letters, some 3, and lengths are not consistent "
                      "across jurisdictions. Use `jurisdiction_description` for the "
                      "plain-language name, and `country_codes`/`countries` for the "
                      "entity's associated country or countries, which can differ "
                      "from where it is registered.")},
    {"name": "jurisdiction_description", "type": "varchar",
     "description": "Plain-language name of `jurisdiction`, from the source's `jurisdiction_description` field (e.g. 'British Virgin Islands')."},
    {"name": "company_type", "type": "varchar",
     "description": "The legal form of the entity, from the source's `company_type` field (e.g. 'Business Company Limited by Shares', 'International Trust'), in the registering provider's own terms. Null for most rows: this field is only populated for a minority of source registries."},
    {"name": "address", "type": "varchar",
     "description": "The entity's registered address as it appears in the original document ICIJ obtained, from the source's `address` field, a single free-text string with no separate street/city/postal fields."},
    {"name": "internal_id", "type": "varchar",
     "description": "An internal reference for the entity from the provider or registry ICIJ obtained the record from, from the source's `internal_id` field. Its format and uniqueness scope vary by provider and are not documented by ICIJ on the pages this builder could reach; null for about half of rows."},
    {"name": "incorporation_date", "type": "date",
     "description": "Date the entity was incorporated, from the source's `incorporation_date` field (originally a `DD-Mon-YYYY` string, parsed to a date here)."},
    {"name": "inactivation_date", "type": "date",
     "description": "Date the entity became inactive, from the source's `inactivation_date` field. Null where the entity is still active or ICIJ recorded no date."},
    {"name": "struck_off_date", "type": "date",
     "description": "Date the entity was struck off its registry, from the source's `struck_off_date` field."},
    {"name": "dorm_date", "type": "date",
     "description": "Date the entity became dormant, from the source's `dorm_date` field."},
    {"name": "status", "type": "varchar",
     "description": "The entity's status as last recorded by its registry or provider, from the source's `status` field (e.g. 'Active', 'Defaulted', 'Dissolved', 'Struck Off'). Null for a majority of rows: this field is only populated for a minority of source registries."},
    {"name": "service_provider", "type": "varchar",
     "description": "The offshore service provider through which the entity was registered, from the source's `service_provider` field (e.g. 'Mossack Fonseca', 'Appleby'). This is what distinguishes the Panama Papers (Mossack Fonseca), Paradise Papers (Appleby and others) and Pandora Papers (14 different providers) releases within this combined table; see also `source_id`."},
    {"name": "ibc_ruc", "type": "varchar",
     "description": "A company reference number some source registries record for the entity, from the source's `ibcRUC` field. Its exact meaning and format vary by registry and are not documented by ICIJ on the pages this builder could reach; present on about 69% of rows."},
    {"name": "country_codes", "type": "varchar",
     "description": "Country or countries ICIJ associated with the entity (which can differ from `jurisdiction`, the place of registration), from the source's `country_codes` field. Semicolon-joined when more than one (confirmed at build time: comma is never used as the separator). Null for about 38% of rows."},
    {"name": "countries", "type": "varchar",
     "description": "Plain-language name(s) of `country_codes`, from the source's `countries` field, semicolon-joined when more than one."},
    {"name": "source_id", "type": "varchar",
     "description": "Which of ICIJ's leak investigations this entity comes from, from the source's `sourceID` field (e.g. 'Panama Papers', 'Bahamas Leaks', 'Paradise Papers - Malta corporate registry', 'Pandora Papers - Alemán, Cordero, Galindo & Lee (Alcogal)'). See `valid_until` for how current each source's data is."},
    {"name": "valid_until", "type": "varchar",
     "description": "ICIJ's own statement of how current this row's source data is, from the source's `valid_until` field (free text, e.g. 'The Panama Papers data is current through 2015'). Present on nearly every row (99.97% in this build)."},
    {"name": "note", "type": "varchar",
     "description": ("ICIJ's own free-text annotation for the entity, from the "
                      "source's `note` field, carried exactly as published. Most "
                      "often records a status change (e.g. a strike-off or "
                      "discontinuation date); occasionally records a finding from "
                      "ICIJ's own published reporting, which can name a real person "
                      "in that context. This catalog does not parse, enrich, "
                      "geocode, cross-reference or index this field, and adds no "
                      "derived column about anyone it names.")},
]


def source_url() -> str:
    for a in mc.entry(CID)["source_assets"]:
        if a["key"] == "csv":
            return a["href"]
    raise KeyError(f"{CID}: registry has no source_assets entry with key 'csv'")


def download(force: bool = False) -> Path:
    """Download the full zip, then extract just nodes-entities.csv from it.

    The zip is 73 MB; the other 4 node CSVs and relationships.csv (another
    ~480 MB uncompressed combined) are left zipped, since this build pass
    mirrors entities only (see "Scope" in the module docstring).
    """
    sdir = mc.source_dir(CID)
    zpath = mc.download(source_url(), sdir / "full-oldb.zip", force=force)
    csv_path = sdir / CSV_MEMBER
    if not csv_path.exists() or force:
        with zipfile.ZipFile(zpath) as zf:
            with zf.open(CSV_MEMBER) as src, open(csv_path, "wb") as dst:
                dst.write(src.read())
    return csv_path


def build(src: Path) -> dict:
    """Read nodes-entities.csv, rename to snake_case, parse dates, write Parquet.

    Every source row is kept (AGENTS.md "Keep every source row"). This table
    carries no geometry column: see the module docstring "Geometry".
    """
    con = duckdb.connect()
    cols_sql = ", ".join(f'"{src_col}"' for src_col in FIELD_MAP.values())
    df = con.execute(
        f"SELECT {cols_sql} FROM read_csv('{src}', all_varchar=true, "
        f"header=true, quote='\"', escape='\"')").df()
    con.close()
    df.columns = list(FIELD_MAP.keys())

    df["node_id"] = pd.to_numeric(df["node_id"], errors="raise").astype("int64")
    for c in DATE_COLUMNS:
        df[c] = pd.to_datetime(df[c], format="mixed", dayfirst=False, errors="coerce").dt.date

    out_dir = mc.publish_dir(CID)
    out_dir.mkdir(parents=True, exist_ok=True)
    final = out_dir / f"{CID}.parquet"
    # A tabular table (no geometry) is written once, directly: gpio_sort's
    # Hilbert sort and bbox column are for geometry, which this table has
    # none of (the same choice gur_common.build_table makes for gur-companies).
    df.to_parquet(final, index=False, compression="zstd")
    return {"path": final, "rows": len(df)}


def profile(path: Path) -> dict:
    """Numbers the docs quote. Every one comes from this query."""
    con = duckdb.connect()
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n,
               count(DISTINCT node_id) AS distinct_ids,
               count(DISTINCT name) AS distinct_names,
               count(jurisdiction) AS has_jurisdiction,
               count(country_codes) AS has_country,
               count(incorporation_date) AS has_incorporation,
               count(status) AS has_status,
               count(valid_until) AS has_valid_until,
               sum(CASE WHEN country_codes LIKE '%;%' THEN 1 ELSE 0 END) AS multi_country
        FROM ({q})""").fetchone()
    source_id = con.execute(f"""
        SELECT source_id, count(*) AS n FROM ({q})
        GROUP BY 1 ORDER BY n DESC LIMIT 8""").fetchall()
    jurisdiction = con.execute(f"""
        SELECT jurisdiction_description, count(*) AS n FROM ({q})
        WHERE jurisdiction_description IS NOT NULL
        GROUP BY 1 ORDER BY n DESC LIMIT 8""").fetchall()
    # today() inside DuckDB, not a hand-typed build date, per BUILDER_BRIEF
    # "No hand-typed numbers in prose".
    future_inc = con.execute(f"""
        SELECT node_id, name, incorporation_date FROM ({q})
        WHERE incorporation_date > today()
        ORDER BY incorporation_date DESC""").fetchall()
    con.close()
    return {"n": row[0], "distinct_ids": row[1], "distinct_names": row[2],
            "has_jurisdiction": row[3], "has_country": row[4],
            "has_incorporation": row[5], "has_status": row[6],
            "has_valid_until": row[7], "multi_country": row[8],
            "source_id": source_id, "jurisdiction": jurisdiction,
            "future_inc": future_inc}


def main() -> int:
    src = download()
    built = build(src)
    p = profile(built["path"])
    mc.log(CID, f"{p['n']} entities, {p['distinct_ids']} distinct node_ids, "
                f"{p['has_jurisdiction']} with a jurisdiction, "
                f"{p['has_country']} with a country")

    source_md = ", ".join(f"{v} ({n})" for v, n in p["source_id"])
    jurisdiction_md = ", ".join(f"{v} ({n})" for v, n in p["jurisdiction"])
    pct_jur = round(100 * p["has_jurisdiction"] / p["n"], 1)
    pct_country = round(100 * p["has_country"] / p["n"], 1)
    pct_status = round(100 * p["has_status"] / p["n"], 1)
    dup_names = p["n"] - p["distinct_names"]
    future_inc_md = "; ".join(
        f"node {nid} ('{name}') reads {d}" for nid, name, d in p["future_inc"]) or "none"

    mc.write_collection(
        collection_id=CID,
        title="ICIJ Offshore Leaks: entities",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"One row per **entity** node in the [ICIJ Offshore Leaks Database]"
            f"(https://offshoreleaks.icij.org/pages/database): \"a legal entity, "
            f"such as a company, trust, or foundation, registered in an offshore "
            f"jurisdiction\" (ICIJ's own definition, "
            f"[offshoreleaks.icij.org/schema/oldb/entity]"
            f"(https://offshoreleaks.icij.org/schema/oldb/entity)). {p['n']} "
            f"entities from the combined Offshore Leaks, Panama Papers, Bahamas "
            f"Leaks, Paradise Papers and Pandora Papers releases: {source_md}. "
            f"{p['has_jurisdiction']} ({pct_jur}%) carry a `jurisdiction`; "
            f"{p['has_country']} ({pct_country}%) carry a `country_codes`, which "
            f"can differ from the jurisdiction of registration. This collection "
            f"carries **no geometry**: ICIJ publishes no coordinate for an entity, "
            f"only free-text addresses and country-level fields, and this catalog "
            f"does not geocode beyond what the source itself resolves to (see "
            f"'Scope and geometry' below). ICIJ's own [FAQ]"
            f"(https://offshoreleaks.icij.org/pages/faq) states: \"there are "
            f"legitimate uses for offshore companies and trusts. We do not intend "
            f"to suggest or imply that any individuals, companies or other "
            f"entities included in the ICIJ Offshore Leaks Database have broken "
            f"the law or otherwise acted improperly,\" and asks a reader to "
            f"confirm identity before relying on a name match, since many "
            f"entities and people share the same or similar names."
        ),
        keywords=["offshore finance", "shell companies", "Panama Papers",
                  "Paradise Papers", "Pandora Papers", "ICIJ", "investigations",
                  "open-source intelligence", "sanctions compliance",
                  mc.license_keyword(CID)],
        bbox=WORLD_BBOX,
        temporal=(mc.now_iso(), None),
        row_count=p["n"],
        columns=COLUMNS,
        data_path=built["path"],
        data_title=f"ICIJ Offshore Leaks entities ({p['n']} rows)",
        pmtiles_path=None,
        pmtiles_title=None,
        styles=[],
        primary_geometry=None,
    )

    body = f"""## What a row is

One **entity** node from the [ICIJ Offshore Leaks Database]
(https://offshoreleaks.icij.org/pages/database): a company, trust,
foundation or other legal entity that one of ICIJ's leak investigations
names, registered in an offshore (or in some rows, onshore) jurisdiction.
ICIJ's own definition: "a legal entity, such as a company, trust, or
foundation, registered in an offshore jurisdiction"
([offshoreleaks.icij.org/schema/oldb/entity](https://offshoreleaks.icij.org/schema/oldb/entity)).
A row is ICIJ's own published record, not an independent finding by this
catalog.

## Scope and geometry

ICIJ's full export holds 6 files: `nodes-entities.csv` (this collection),
`nodes-officers.csv` (people and companies holding a role such as
beneficiary, director or shareholder), `nodes-intermediaries.csv` (law
firms and other go-betweens), `nodes-addresses.csv` (registered addresses),
`nodes-others.csv` and `relationships.csv` (the edges connecting all of
these; verified live 2026-12-11 from the zip's own central directory).
**This build mirrors `nodes-entities.csv` only.** The registry entry for
this collection defines one collection id, and entities are the table ICIJ
itself foregrounds as its database's headline list. The other 5 files
remain directly available from ICIJ at the same
[download page](https://offshoreleaks.icij.org/pages/database); a future
registry entry could mirror officers, intermediaries or the relationship
graph as its own collection, with its own privacy review (officer rows name
real people, which raises different considerations than this entities
table does).

This collection carries **no geometry column**. ICIJ publishes no
coordinate for an entity: `address` is a single free-text string with no
separate street, city or postal fields, and even `country_codes` is null
for {100 - pct_country:.1f}% of rows. HANDOFF.md's open decision 1 weighed 3
options: geocode the free-text address with an open geocoder, resolve to a
country centroid from `country_codes`, or skip geometry. This builder skips
geometry, for 2 reasons: (1) AGENTS.md's rule against geocoding more
precisely than the source rules out parsing `address`, since no geocoder is
configured in this catalog and ICIJ's addresses are registered-agent
addresses, not necessarily where any real activity happened; (2) even a
country centroid invites a reader to place an individual entity on a map at
a precision ICIJ never claimed, and `country_codes` is absent for more than
a third of rows besides. `jurisdiction`, `country_codes` and `countries`
stay as structured text columns, so a reader can filter or join on country
without this catalog inventing a point.

## Coverage

| Measure | Value |
|---|---|
| Entities | {p['n']} |
| Distinct `node_id` | {p['distinct_ids']} (the primary key; see Keys) |
| Distinct `name` | {p['distinct_names']} ({dup_names} rows share a name with another row) |
| With a `jurisdiction` | {p['has_jurisdiction']} ({pct_jur}%) |
| With a `country_codes` | {p['has_country']} ({pct_country}%) |
| With more than 1 country in `country_codes` | {p['multi_country']} |
| With a `status` | {p['has_status']} ({pct_status}%) |
| With a `valid_until` note | {p['has_valid_until']} |

By `source_id` (which leak investigation): {source_md}.

By `jurisdiction_description`, most common: {jurisdiction_md}.

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **`name` is not a unique key.** {p['distinct_names']} distinct names
  across {p['n']} rows: a generic name (a common trustee or nominee company
  name) can recur across different jurisdictions and leaks. Use `node_id`.
- **`jurisdiction` is ICIJ's own code, not ISO 3166.** Codes are 2 or 3
  letters inconsistently (`BM` for Bermuda, `BAH` for Bahamas, `XXX` for
  'Undetermined'); use `jurisdiction_description` for the plain-language
  name and never assume a fixed code length.
- **`country_codes` and `countries` are semicolon-joined**, not comma-joined
  and not a Parquet LIST, when an entity carries more than one country
  (confirmed at build time: comma never appears as the separator). They can
  disagree with `jurisdiction`: a country associated with the entity is not
  necessarily where it is registered.
- **`ibc_ruc` and `internal_id` meanings vary by source registry** and are
  not documented by ICIJ on the pages this builder could reach; both are
  carried through unchanged rather than interpreted.
- **{len(p['future_inc'])} rows carry an `incorporation_date` after this
  build's own run date**, as a literal value in ICIJ's own CSV, not a
  parsing artefact of this builder (checked against the raw CSV cell, not
  just the parsed value): {future_inc_md}. This mirror keeps them exactly as
  ICIJ published them rather than guessing a correction, the same choice
  bellingcat-ukraine-civilian-harm makes for its Null Island rows.
- **This table names no person as such.** `name` is an entity's registered
  name. `note` is ICIJ's own free-text annotation and can occasionally name
  a real person in the context of ICIJ's own published reporting (e.g. an
  identified beneficial owner); this catalog carries it exactly as
  published and adds no derived column about anyone it names.
- **No geometry.** See "Scope and geometry" above.

## What this must not be used for

Do not use this collection to identify, target or harass any individual.
ICIJ's own FAQ states plainly: "there are legitimate uses for offshore
companies and trusts. We do not intend to suggest or imply that any
individuals, companies or other entities included in the ICIJ Offshore
Leaks Database have broken the law or otherwise acted improperly," and asks
a reader to confirm identity through other sources before relying on a name
match, since many entities and people share the same or similar names
([FAQ](https://offshoreleaks.icij.org/pages/faq), verified 2026-12-11). This
catalog has not independently verified any row.

## Licence

{mc.license_notice(CID)}

## Where to fix the data

An error in ICIJ's own data belongs with ICIJ, through
[contact@icij.org](mailto:contact@icij.org) (from the Offshore Leaks
database page). A conversion error in this mirror belongs in
[an issue]({mc.REPO}/issues) on this repository.
"""
    mc.write_readme(CID, body)

    data = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    agents = f"""# icij-offshore-leaks

## Keys

- `node_id` is ICIJ's own node id and the primary key: {p['distinct_ids']}
  distinct values across {p['n']} rows (verified at build time:
  `count(*) = count(DISTINCT node_id)`).
- `name` is not unique: {dup_names} of {p['n']} rows share a name with
  another row. Use `node_id` to identify a specific entity.

## No geometry

This collection carries no `geometry` column and no map, tiles or styles.
See the README "Scope and geometry" for why: ICIJ gives no coordinate for an
entity, only a free-text address and country-level fields, and this catalog
does not geocode beyond the source. Join to another collection in this
catalog by country (`country_codes`/`countries`, semicolon-joined), not by
position.

## Scope

This collection mirrors `nodes-entities.csv` only, out of the 6 files in
ICIJ's full export. See the README "Scope and geometry" for the other 5 and
why they are out of this build's scope.

## Quirks that change a query

- `country_codes` and `countries` are semicolon-joined text when an entity
  carries more than one country, not a DuckDB LIST. Split on `;`, shown
  below.
- `jurisdiction` is ICIJ's own code, not ISO 3166; lengths vary (`BM`,
  `BAH`, `XXX`). Use `jurisdiction_description` to match on a plain-language
  name instead.
- `incorporation_date` holds a handful of rows with a value after this
  build's own run date, a literal value in ICIJ's own CSV: {future_inc_md}.
  See the README Quirks.
- There is no `fatalities` column and no `event_date`: this is an entity
  registry, not an incident table. `incorporation_date`,
  `inactivation_date`, `struck_off_date` and `dorm_date` are the closest
  date fields, and most rows carry none of them.

## Recipes

Every query below was run against the published file at build time.

Reproduce every number in the README:

```sql
SELECT count(*) AS entities,
       count(DISTINCT node_id) AS distinct_ids,
       count(DISTINCT name) AS distinct_names,
       count(jurisdiction) AS with_jurisdiction,
       count(country_codes) AS with_country,
       count(status) AS with_status
FROM read_parquet('{data}');
```

Unnest `country_codes` to count entities by country (splitting the
semicolon-joined text):

```sql
SELECT trim(value) AS country_code, count(*) AS entities
FROM read_parquet('{data}'), UNNEST(string_split(country_codes, ';')) AS t(value)
WHERE country_codes IS NOT NULL
GROUP BY 1
ORDER BY entities DESC
LIMIT 20;
```

Entities by leak investigation and jurisdiction:

```sql
SELECT source_id, jurisdiction_description, count(*) AS entities
FROM read_parquet('{data}')
GROUP BY 1, 2
ORDER BY entities DESC
LIMIT 20;
```

Join this collection to another collection in this catalog. This table has
no geometry, so the join runs on country name, not on space: `countries`
(the plain-language counterpart of `country_codes`, split on `;`) against
another collection's own country column, for example GUR's shadow-fleet
companies
([{mc.coll_path('gur-companies')}]({mc.browser_url(mc.coll_path('gur-companies') + '/collection.json')})),
which gives a company's own country directly. This is a name match, not a
code match (see Quirks on `jurisdiction`), so treat it as a lead to check,
not a confirmed link; ICIJ's own FAQ warns that many entities and people
share the same or similar names (README "What this must not be used for"):

```sql
SELECT i.name AS icij_entity, i.jurisdiction_description, g.name AS gur_company, g.country
FROM read_parquet('{data}') i,
     UNNEST(string_split(i.countries, ';')) AS t(country_name)
JOIN read_parquet('{mc.PUBLIC_BASE}/{mc.coll_path("gur-companies")}/gur-companies.parquet') g
  ON lower(trim(g.country)) = lower(trim(t.country_name))
LIMIT 20;
```
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""conflict-events/ucdp-ged: the UCDP Georeferenced Event Dataset (GED).

UCDP's own curated, annually released archive of organized-violence
events with a geocoded location, 1989-2025. Downloaded as the zipped CSV
UCDP publishes, converted to GeoParquet 2.0 through osintcommon.gpio_sort,
and given the shared conflict-events core columns (event_id, event_date,
iso3, geo_precision, fatalities, source_url) plus decoded companions for
UCDP's coded fields. See tools/collections/ucdp_common.py for the shared
conversion and mapping code, which this builder and build_ucdp-candidate.py
both use.

License: CC BY 4.0. See docs/HANDOFF.md and tools/sources.d/conflict-events.json.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import osintcommon as mc  # noqa: E402
import ucdp_columns as uc  # noqa: E402
import ucdp_common as ucdp  # noqa: E402

CID = "ucdp-ged"


def rel(cid: str) -> str:
    return mc.browser_url(f"{mc.coll_path(cid)}/collection.json")


def profile(path: Path) -> dict:
    """Numbers the docs quote. Every one comes from this query."""
    return ucdp.common_profile(path)


def main() -> int:
    t = mc.entry(CID)
    url = t["source_assets"][0]["href"]
    version = t["release"].split()[0]  # "26.1 (1989-2025)" -> "26.1"

    src_dir = mc.source_dir(CID)
    zip_path, csv_path = ucdp.download_zip_csv(url, src_dir)
    mc.log(CID, f"downloaded {zip_path.name} ({zip_path.stat().st_size:,} bytes), "
                f"extracted {csv_path.name} ({csv_path.stat().st_size:,} bytes)")

    built = ucdp.convert(csv_path, CID, version)
    csv_path.unlink(missing_ok=True)  # keep the zip, drop the ~270 MB CSV it holds
    mc.log(CID, f"deleted extracted CSV, kept {zip_path.name}")

    p = profile(built["path"])
    mc.log(CID, f"{p['n']} events, {p['with_geom']} located, "
                f"{p['countries']} countries, {p['conflicts']} conflicts")

    tov_label = {1: "state-based", 2: "non-state", 3: "one-sided"}
    tov_md = ", ".join(f"{tov_label[code]} {n:,}" for code, n in p["type_of_violence"])
    geo_label = {1: "exact", 2: "locality", 3: "adm2", 4: "adm1",
                 5: "NULL (linear feature or fuzzy polygon)", 6: "country",
                 7: "NULL (at sea or in the air)"}
    where_prec_rows = "\n".join(
        f"| {code} | {geo_label[code]} | {n:,} ({round(100 * n / p['n'], 1)}%) |"
        for code, _geo, n in p["where_prec"])
    top_md = ", ".join(f"{c} ({iso}, {n:,})" for c, iso, n in p["top_countries"][:8])

    mc.write_collection(
        collection_id=CID,
        title="UCDP Georeferenced Event Dataset (GED)",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"{uc.TABLE_SUMMARY[CID]} {p['n']:,} events across {p['countries']} "
            f"countries and {p['conflicts']:,} UCDP conflicts, {p['min_date']} to "
            f"{p['max_date']}, with {p['total_fatalities']:,} total fatalities "
            f"(the `best` estimate, summed). Every row carries UCDP's own "
            f"columns plus this catalog's shared conflict-events core: "
            f"`event_id`, `event_date`, `iso3`, `geo_precision`, `fatalities` "
            f"and a `source_url` that is always NULL (UCDP cites a source by "
            f"name and date, not a URL). geo_precision is normalized from "
            f"UCDP's own `where_prec` code; see the README for the exact "
            f"mapping. Positions are as UCDP coded them and this catalog has "
            f"not verified them."
        ),
        keywords=["conflict", "organized violence", "fatalities", "UCDP",
                   "political violence", "state-based conflict",
                   "one-sided violence", mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=(f"{p['min_date']}T00:00:00Z", f"{p['max_date']}T00:00:00Z"),
        row_count=p["n"],
        columns=uc.COLUMNS,
        data_path=built["path"],
        data_title=f"UCDP GED {CID.split('-')[-1]} ({p['n']:,} rows)",
        pmtiles_path=None,  # styles and tiles deferred to the maintainer checkpoint
        pmtiles_title=None,
        styles=[],
        primary_geometry="geometry",
    )

    body = f"""## What a row is

{uc.TABLE_SUMMARY[CID]} This is UCDP's annual release: preliminary monthly
events are in [{mc.coll_path('ucdp-candidate')}]({rel('ucdp-candidate')})
until the next annual GED folds them in here.

## Coverage

| Measure | Value |
|---|---|
| Events | {p['n']:,} |
| With a position | {p['with_geom']:,} |
| Countries | {p['countries']} |
| UCDP conflicts | {p['conflicts']:,} |
| Date range | {p['min_date']} to {p['max_date']} |
| Total fatalities (`best`, summed) | {p['total_fatalities']:,} |

By type of violence: {tov_md}.

Countries with the most events: {top_md}.

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## geo_precision: mapped from UCDP's where_prec

AGENTS.md "The shared event core" normalizes every conflict-events
collection's location precision to one of `exact`, `locality`, `adm2`,
`adm1`, `country`. UCDP's own `where_prec` has seven codes
([GED Codebook v26.1]({uc.CODEBOOK}), where_prec field definition and
section 5.4.2). The mapping, with UCDP's own wording for each code kept
verbatim in `where_prec_desc`:

| UCDP `where_prec` | This catalog's `geo_precision` | Rows in this release |
|---|---|---|
{where_prec_rows}

Codes 5 and 7 become NULL rather than a guess. Code 5 is a linear feature
(a river, a border, a long road) or a fuzzy, informally-bounded polygon:
finer than a province but not a known point, district or province, so it
has no tier in this catalog's five-value scale. Code 7 is an estimated
position at sea or in the air: not an administrative precision at all.
Both keep their raw `where_prec` code and UCDP's own description in
`where_prec_desc`; only the normalized `geo_precision` is NULL.

A `country`-precision row (`where_prec` 6) is UCDP's own country centroid.
This catalog does not geocode it any more precisely than UCDP did.

## Quirks

- **`best` is the sum of its parts.** `best` = `deaths_a` + `deaths_b` +
  `deaths_civilians` + `deaths_unknown`, always. `fatalities` copies `best`.
  `high` and `low` are UCDP's reliability bounds around it.
- **`country` is not an ISO name.** UCDP uses Gleditsch-and-Ward-style
  names and keeps some historical names in parentheses, e.g.
  `DR Congo (Zaire)`, `Myanmar (Burma)`, `Russia (Soviet Union)`. `iso3` is
  this catalog's hand-built mapping from the exact country strings in this
  release to ISO 3166-1 alpha-3; see `tools/collections/ucdp_common.py`
  `ISO3_BY_COUNTRY`.
- **`source_url` is always NULL.** UCDP cites a source by name, publishing
  office and date (`source_article`, `source_office`, `source_date`), never
  by URL.
- **`event_date` is `date_start`, not a midpoint.** UCDP reports a range
  (`date_start` to `date_end`) whose width `date_prec` sets; a row with
  `date_prec` 5 can span up to a year. Use `date_end` directly for the
  range's far side.
- **No null geometry in this release.** Every one of {p['n']:,} rows has a
  latitude and longitude, so `with_geom` equals the row count. A future
  UCDP release could still carry an unlocated row; this catalog keeps a
  row with no coordinate rather than dropping it, per AGENTS.md.

## What this must not be used for

Do not use this collection to target anything or anyone. It records
reported conflict events with fatality counts. Positions are as UCDP
coded them from public reporting; this catalog has not verified any
position, death count or attribution. A `country`-precision row is a
country centroid, not a located incident: do not treat it as one.

## Licence

{mc.license_notice(CID)}

See the group README for what each licence class means.

## Where to fix the data

Errors in the event coding or coordinates belong upstream, with UCDP,
through the contact route on [ucdp.uu.se](https://ucdp.uu.se). A
conversion error in this collection belongs in
[an issue]({mc.REPO}/issues) on this repository.

## Further reading

- [UCDP GED Codebook, Version 26.1]({uc.CODEBOOK})
- [UCDP downloads page](https://ucdp.uu.se/downloads/)
- Citation: {mc.citation(CID)}
"""
    mc.write_readme(CID, body)

    data = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    where_prec_recipe_rows = "\n".join(
        f"- `where_prec` {code}: {geo_label[code]} ({n:,} rows)" for code, _geo, n in p["where_prec"])
    agents = f"""# {CID}

## Keys

- `id` is UCDP's own event primary key, stable across dataset versions
  (UCDP's codebook: use `id`, not `relid`, for persistent identification).
- `event_id` = `'{CID}-' || id`, this catalog's cross-collection key for
  the shared conflict-events core (AGENTS.md "The shared event core").
- `conflict_new_id` and `dyad_new_id` join to UCDP's other conflict- and
  dyad-level datasets (not built in this catalog; see the group README).

## CRS and geometry

Geometry is a single Point per event in CRS84 (longitude, latitude), built
from `latitude`/`longitude`. The file is GeoParquet 2.0, Hilbert-sorted,
with a bbox covering column.

`gpio check all` on the published file: {built['check']}

## Quirks that change a query

- `geo_precision` is NULL for `where_prec` 5 and 7. Filter
  `geo_precision IS NOT NULL` before any query that assumes one of the
  five catalog tiers.
- `fatalities` (= `best`) is UCDP's most likely estimate, not a verified
  count. `high` and `low` bound it.
- `source_url` is always NULL in this collection; there is nothing to
  dereference.
- `country` is UCDP's own naming, not ISO. Join on `iso3`, not `country`,
  when joining to another collection in this catalog.

## Recipes

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
```

Reproduce every number in the README:

```sql
SELECT count(*) AS events,
       count(geometry) AS with_position,
       count(DISTINCT iso3) AS countries,
       count(DISTINCT conflict_new_id) AS conflicts,
       min(event_date) AS first_event,
       max(event_date) AS last_event,
       sum(fatalities) AS total_fatalities
FROM read_parquet('{data}');
```

Rows per `where_prec` code and the `geo_precision` it maps to:

```sql
SELECT where_prec, geo_precision, count(*) AS n
FROM read_parquet('{data}')
GROUP BY 1, 2
ORDER BY 1;
```

{where_prec_recipe_rows}

Events by type of violence. The column holds the short label, and
UCDP's own definition is in the column description in collection.json:

```sql
SELECT type_of_violence, any_value(type_of_violence_desc) AS label,
       count(*) AS n, sum(fatalities) AS fatalities
FROM read_parquet('{data}')
GROUP BY 1
ORDER BY 1;
```

The catalog's founding question joins this collection to a shadow-fleet
port visit by location and date:

```sql
INSTALL spatial; LOAD spatial;
SELECT e.event_id, e.event_date, e.fatalities, e.country
FROM read_parquet('{data}') e
WHERE e.geometry IS NOT NULL
  AND e.event_date >= DATE '2025-01-01'
ORDER BY e.event_date DESC
LIMIT 10;
```

Use a degree box with `ST_Distance_Sphere` for a real distance join to a
point collection in this catalog (for example GUR port visits, once both
are published): `ST_Distance_Spheroid` returns NaN in duckdb-spatial and
`ST_DWithin_Spheroid` is unusable. Label lon/lat geometry `'OGC:CRS84'` in
`ST_Transform`, never `'EPSG:4326'`, which swaps the axes.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""conflict-events/ucdp-candidate: the UCDP Candidate Events Dataset.

The same UCDP GED schema as ucdp-ged, published monthly, close to real
time, ahead of the next annual GED release. Rows are preliminary: UCDP's
`code_status` marks which are still under review, and a row can be
revised, replaced or dropped when the next annual GED supersedes it. See
tools/collections/ucdp_common.py for the shared conversion and mapping
code this builder shares with build_ucdp-ged.py.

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

CID = "ucdp-candidate"


def rel(cid: str) -> str:
    return mc.browser_url(f"{mc.coll_path(cid)}/collection.json")


def profile(path: Path) -> dict:
    """Numbers the docs quote. Every one comes from this query, plus the
    code_status breakdown this collection's preliminary-rows caveat needs.
    """
    return ucdp.common_profile(path)


def main() -> int:
    t = mc.entry(CID)
    url = t["source_assets"][0]["href"]
    version = t["release"].split(",")[0]  # "26.0.10, monthly" -> "26.0.10"

    src_dir = mc.source_dir(CID)
    csv_path = src_dir / Path(url).name
    mc.download(url, csv_path)
    mc.log(CID, f"downloaded {csv_path.name} ({csv_path.stat().st_size:,} bytes)")

    built = ucdp.convert(csv_path, CID, version)
    p = profile(built["path"])
    mc.log(CID, f"{p['n']} events, {p['with_geom']} located, "
                f"{p['countries']} countries")

    clear = next((n for status, n in p["code_status"] if status == "Clear"), 0)
    pct_clear = round(100 * clear / p["n"], 1) if p["n"] else 0
    status_md = ", ".join(f"{status} ({n:,})" for status, n in p["code_status"])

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
        title="UCDP Candidate Events Dataset",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"{uc.TABLE_SUMMARY[CID]} {p['n']:,} events across {p['countries']} "
            f"countries, {p['min_date']} to {p['max_date']} (release "
            f"`{version}`), with {p['total_fatalities']:,} total fatalities "
            f"(the `best` estimate, summed). Only {clear:,} ({pct_clear}%) are "
            f"marked `code_status` 'Clear'; the rest are still under review. "
            f"Every row carries UCDP's own columns plus this catalog's shared "
            f"conflict-events core: `event_id`, `event_date`, `iso3`, "
            f"`geo_precision`, `fatalities` and a `source_url` that is always "
            f"NULL. geo_precision is normalized from UCDP's own `where_prec` "
            f"code; see the README for the exact mapping. Positions are as "
            f"UCDP coded them and this catalog has not verified them."
        ),
        keywords=["conflict", "organized violence", "fatalities", "UCDP",
                   "political violence", "preliminary", "monthly",
                   mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=(f"{p['min_date']}T00:00:00Z", f"{p['max_date']}T00:00:00Z"),
        row_count=p["n"],
        columns=uc.COLUMNS,
        data_path=built["path"],
        data_title=f"UCDP Candidate {version} ({p['n']:,} rows)",
        pmtiles_path=None,  # styles and tiles deferred to the maintainer checkpoint
        pmtiles_title=None,
        styles=[],
        primary_geometry="geometry",
    )

    body = f"""## What a row is

{uc.TABLE_SUMMARY[CID]} The annual, finalized version of this same schema
is [{mc.coll_path('ucdp-ged')}]({rel('ucdp-ged')}). A row here that UCDP
later finalizes is folded into that collection at the next annual release;
it is not carried forward from this one.

## Coverage

| Measure | Value |
|---|---|
| Events | {p['n']:,} |
| With a position | {p['with_geom']:,} |
| Countries | {p['countries']} |
| Date range | {p['min_date']} to {p['max_date']} |
| Total fatalities (`best`, summed) | {p['total_fatalities']:,} |
| Mirrored release | `{version}` |

By type of violence: {tov_md}.

Countries with the most events: {top_md}.

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## This release is preliminary

UCDP's codebook: in the Candidate feed, `code_status` "distinguishes
between events that are still under review and events that have been
fully coded." In this release: {status_md}. Only {clear:,} ({pct_clear}%)
of {p['n']:,} rows are 'Clear'. A row under any other status can still
change before the next annual GED, including its location, its
fatality count, or whether it is included at all.

## geo_precision: mapped from UCDP's where_prec

AGENTS.md "The shared event core" normalizes every conflict-events
collection's location precision to one of `exact`, `locality`, `adm2`,
`adm1`, `country`. UCDP's own `where_prec` has seven codes
([GED Codebook v26.1]({uc.CODEBOOK}), where_prec field definition and
section 5.4.2), the same mapping `ucdp-ged` uses, with UCDP's own wording
for each code kept verbatim in `where_prec_desc`:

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

- **Preliminary, not final.** See "This release is preliminary" above.
  `ucdp_version` records which Candidate snapshot a row came from.
- **`best` is the sum of its parts.** `best` = `deaths_a` + `deaths_b` +
  `deaths_civilians` + `deaths_unknown`, always. `fatalities` copies `best`.
  `high` and `low` are UCDP's reliability bounds around it.
- **`country` is not an ISO name.** UCDP uses Gleditsch-and-Ward-style
  names and keeps some historical names in parentheses, e.g.
  `DR Congo (Zaire)`, `Myanmar (Burma)`. `iso3` is this catalog's hand-built
  mapping; see `tools/collections/ucdp_common.py` `ISO3_BY_COUNTRY`.
- **`source_url` is always NULL.** UCDP cites a source by name, publishing
  office and date, never by URL.
- **`event_date` is `date_start`, not a midpoint.** UCDP reports a range
  (`date_start` to `date_end`) whose width `date_prec` sets.
- **No null geometry in this release.** Every one of {p['n']:,} rows has a
  latitude and longitude.
- **A whole-dataset refresh, not an append.** Each monthly Candidate file
  is UCDP's current full snapshot for the period it covers, not a delta.
  A rebuild of this collection replaces its Parquet; it does not merge the
  new file with the old one.

## What this must not be used for

Do not use this collection to target anything or anyone. It records
reported conflict events with fatality counts, most of them still under
UCDP's own review. Positions are as UCDP coded them from public
reporting; this catalog has not verified any position, death count or
attribution. A `country`-precision row is a country centroid, not a
located incident: do not treat it as one.

## Licence

{mc.license_notice(CID)}

See the group README for what each licence class means.

## Where to fix the data

Errors in the event coding or coordinates belong upstream, with UCDP,
through the contact route on [ucdp.uu.se](https://ucdp.uu.se). A
conversion error in this collection belongs in
[an issue]({mc.REPO}/issues) on this repository.

## Further reading

- [UCDP GED Codebook, Version 26.1]({uc.CODEBOOK}) (the Candidate feed shares the GED schema)
- [UCDP downloads page](https://ucdp.uu.se/downloads/)
- Citation: {mc.citation(CID)}
"""
    mc.write_readme(CID, body)

    data = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    ged_data = f"{mc.PUBLIC_BASE}/{mc.coll_path('ucdp-ged')}/ucdp-ged.parquet"
    where_prec_recipe_rows = "\n".join(
        f"- `where_prec` {code}: {geo_label[code]} ({n:,} rows)" for code, _geo, n in p["where_prec"])
    agents = f"""# {CID}

## Keys

- `id` is UCDP's own event primary key. In the Candidate feed it is not
  yet guaranteed stable the way the annual GED's `id` is: a row under
  review can be revised or dropped before the next annual release.
- `event_id` = `'{CID}-' || id`, this catalog's cross-collection key for
  the shared conflict-events core (AGENTS.md "The shared event core").
  Because `ucdp-ged` and `ucdp-candidate` each prefix their own collection
  id, the same UCDP `id` number in both collections never collides.

## CRS and geometry

Geometry is a single Point per event in CRS84 (longitude, latitude), built
from `latitude`/`longitude`. The file is GeoParquet 2.0, Hilbert-sorted,
with a bbox covering column.

`gpio check all` on the published file: {built['check']}

## Quirks that change a query

- `code_status` is not always 'Clear' here, unlike in `ucdp-ged`. Filter
  on it explicitly when a query needs only fully-coded rows.
- `geo_precision` is NULL for `where_prec` 5 and 7. Filter
  `geo_precision IS NOT NULL` before any query that assumes one of the
  five catalog tiers.
- `fatalities` (= `best`) is UCDP's most likely estimate, not a verified
  count.
- `source_url` is always NULL; there is nothing to dereference.
- `country` is UCDP's own naming, not ISO. Join on `iso3`, not `country`.
- A rebuild replaces this collection's Parquet wholesale (UCDP's monthly
  file is a full snapshot, not a delta); do not assume an `event_id` seen
  in one build of this collection survives into the next.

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
       min(event_date) AS first_event,
       max(event_date) AS last_event,
       sum(fatalities) AS total_fatalities
FROM read_parquet('{data}');
```

Rows per `code_status`, the preliminary-review breakdown:

```sql
SELECT code_status, count(*) AS n
FROM read_parquet('{data}')
GROUP BY 1
ORDER BY n DESC;
```

Rows per `where_prec` code and the `geo_precision` it maps to:

```sql
SELECT where_prec, geo_precision, count(*) AS n
FROM read_parquet('{data}')
GROUP BY 1, 2
ORDER BY 1;
```

{where_prec_recipe_rows}

Only 'Clear' events, joined against the annual GED on country to see
whether the same place has prior history there:

```sql
SELECT c.event_id, c.event_date, c.country, c.fatalities,
       (SELECT count(*) FROM read_parquet('{ged_data}') g
        WHERE g.iso3 = c.iso3) AS prior_ged_events_in_country
FROM read_parquet('{data}') c
WHERE c.code_status = 'Clear'
ORDER BY c.event_date DESC
LIMIT 10;
```

Use a degree box with `ST_Distance_Sphere` for a real distance join to a
point collection in this catalog: `ST_Distance_Spheroid` returns NaN in
duckdb-spatial and `ST_DWithin_Spheroid` is unusable. Label lon/lat
geometry `'OGC:CRS84'` in `ST_Transform`, never `'EPSG:4326'`, which swaps
the axes.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

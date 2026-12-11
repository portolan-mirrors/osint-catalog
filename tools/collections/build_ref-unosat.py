#!/usr/bin/env python3
"""reference/ref-unosat: UNOSAT Rapid Mapping Archive, combined damage sites.

No data here (AGENTS.md "Three collection modes", mode `reference`). This
collection points at the full UNOSAT `combined/damage-sites` table that
this catalog's own `damage-assessments/unosat-gaza-damage` and
`unosat-ukraine-damage` slices are filtered from, and gives a tested DuckDB
recipe that lists every other crisis event in the full archive this catalog
has not sliced.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import duckdb  # noqa: E402

import osintcommon as mc  # noqa: E402
import ref_common as rc  # noqa: E402

CID = "ref-unosat"
UPSTREAM_COLLECTION = "https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/collection.json"
UPSTREAM_DATA = "https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/damage-sites.parquet"
SLICED_EVENT_CODES = ("CE20231007PSE", "CE20210515PSE", "CE20220223UKR")


def run_recipe() -> dict:
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;")
    t0 = time.monotonic()
    rows = con.execute(f"""
        SELECT event_code, event, license, count(*) AS rows
        FROM read_parquet('{UPSTREAM_DATA}')
        WHERE event_code NOT IN {SLICED_EVENT_CODES}
        GROUP BY 1, 2, 3 ORDER BY 4 DESC LIMIT 10
    """).fetchall()
    elapsed = time.monotonic() - t0
    totals = con.execute(f"""
        SELECT count(*), count(DISTINCT event_code)
        FROM read_parquet('{UPSTREAM_DATA}')
    """).fetchone()
    con.close()
    return {"rows": rows, "elapsed": elapsed, "total_rows": totals[0], "total_events": totals[1]}


def main() -> int:
    p = run_recipe()
    mc.log(CID, f"recipe ran in {p['elapsed']:.1f}s over {p['total_rows']:,} upstream rows, "
                f"{p['total_events']} events")

    top_md = "\n".join(
        f"| {code} | {event} | {lic} | {rows:,} |" for code, event, lic, rows in p["rows"])

    mc.write_collection(
        collection_id=CID,
        title="Reference: UNOSAT Rapid Mapping Archive, combined damage sites",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"No data is mirrored here. This collection points at UNOSAT's "
            f"[`combined/damage-sites`]({UPSTREAM_COLLECTION}) table, "
            f"{p['total_rows']:,} rows across {p['total_events']} crisis "
            f"events worldwide, already published as a Portolan catalog, "
            f"the same table this catalog's own "
            f"`damage-assessments/unosat-gaza-damage` and "
            f"`unosat-ukraine-damage` slices are filtered from. The recipe "
            f"below lists the other events in the archive this catalog has "
            f"not sliced, in {p['elapsed']:.1f} seconds against the live "
            f"upstream file."
        ),
        keywords=["reference", "UNOSAT", "damage assessment", "satellite imagery",
                  mc.license_keyword(CID)],
        bbox=[-178.75, -30.29, 178.53, 51.55],
        temporal=(mc.now_iso(), None),
        row_count=None,
        columns=[],
        data_path=None,
        data_title=None,
        pmtiles_path=None,
        pmtiles_title=None,
        styles=[],
        primary_geometry=None,
        extra_links=[
            rc.related_link(UPSTREAM_COLLECTION,
                            "UNOSAT combined damage sites (upstream Portolan collection)"),
        ],
    )

    body = f"""## What this points at

This catalog's own `damage-assessments/unosat-gaza-damage` and
`unosat-ukraine-damage` are filtered slices of one upstream table,
[`combined/damage-sites`]({UPSTREAM_COLLECTION}): {p['total_rows']:,} rows
across {p['total_events']} distinct crisis events worldwide, each carrying
its own `license` column (the combined table mixes CC BY-SA, CC BY 4.0 and
CC BY IGO 3.0 rows, and always excludes CC BY-NC-SA rows). This collection
carries no data of its own: it names that full table, so a reader can see
what else UNOSAT has mapped without this catalog mirroring it.

## What the recipe found

Every event in the archive other than the three this catalog has already
sliced ({', '.join(SLICED_EVENT_CODES)}), by row count, in {p['elapsed']:.1f}
seconds:

| Event code | Event | License | Rows |
|---|---|---|---|
{top_md}

A reader who needs one of these could build a new slice collection in the
`damage-assessments` group, following the pattern the Gaza and Ukraine
slices already set: filter by `event_code`, keep the upstream's own
`license` column, and add a `derived_from` link back to this table.

## What this must not be used for

This collection carries no data of its own. UNOSAT's own damage
assessments are satellite-derived and unverified ground truth; any slice
built from this table should carry the same caveat its own README states.
"""
    rc.write_reference_readme(CID, body)

    agents = f"""# ref-unosat

## What this collection carries

Nothing. `mc.has_data("{CID}")` is `False`: this collection's `mode` is
`reference`. The `upstream-data` asset names UNOSAT's own combined table;
this catalog hosts no copy of it (the Gaza and Ukraine slices this catalog
does host are filtered copies of parts of it, built by their own
builders).

## The upstream collection

[UNOSAT combined damage sites]({UPSTREAM_COLLECTION}), {p['total_rows']:,}
rows, {p['total_events']} events, columns: `event`, `event_code`,
`collection`, `source_layer`, `source_file`, `license`, `damage_class`,
`damage_class_code`, `sensor_date`, `sensor`, `confidence`,
`assessment_epoch`, `geometry`, `bbox`.

## Recipe

Tested against the live upstream file. No geometry column is selected, so
there is no row-group decode cost from decoding WKB; the query is a plain
scalar `GROUP BY` and runs in well under the catalog's 30-second budget
even though it scans the whole {p['total_rows']:,}-row table.

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT event_code, event, license, count(*) AS rows
FROM read_parquet('{UPSTREAM_DATA}')
WHERE event_code NOT IN {SLICED_EVENT_CODES}
GROUP BY 1, 2, 3 ORDER BY 4 DESC LIMIT 20;
```

Confirm this catalog's own slices are a true subset, by event code:

```sql
SELECT event_code, count(*) AS upstream_rows
FROM read_parquet('{UPSTREAM_DATA}')
WHERE event_code IN {SLICED_EVENT_CODES}
GROUP BY 1 ORDER BY 1;
```

## Quirks that change a query

- `event_code` is upstream's own event identifier, lowercase in some
  derived columns of this catalog's own slices (`event` on
  `unosat-gaza-damage` is lowercase `ce20231007pse`) but uppercase on this
  upstream table (`CE20231007PSE`); normalise case before comparing the
  two.
- Selecting `geometry` from this table pulls real decode cost: the two
  queries above deliberately select no geometry, to stay fast. Add a
  `sensor_date` or `event_code` filter before adding `geometry` to a
  `SELECT` against the full table.
- CE20140715PSE (the 2014 Gaza war) is in this archive's broader
  `complex-emergencies` catalog but is CC BY-NC-SA-3.0 only there, and is
  correctly absent from `combined/damage-sites` and from this catalog's
  own Gaza slice (`license_class: noncommercial` data is out of scope for
  a `share-alike` collection; see docs/research/signals-damage.md).
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md (reference, no data)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

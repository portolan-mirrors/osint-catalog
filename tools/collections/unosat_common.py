"""Shared build step for the UNOSAT damage-assessment slices.

`unosat-gaza-damage` and `unosat-ukraine-damage` (damage-assessments group)
are both `mode: slice` collections (AGENTS.md "Three collection modes").
Neither re-mirrors UNOSAT's data: the upstream already exists as a Portolan
catalog at https://data.source.coop/portolan-mirrors/unosat, and each slice
reads the upstream `combined/damage-sites` GeoParquet over HTTP with DuckDB,
filters it to one area's UNOSAT event code(s), and writes only the matching
rows. The upstream holds 5,916,005 rows catalog-wide; this module never
downloads it whole (docs/BUILDER_BRIEF.md "Slices of other Portolan
catalogs").

Both slices share:

- the same upstream collection (`UPSTREAM_COLLECTION_URL` below);
- the same 13 carried-forward columns (`COLUMNS` below), documented from the
  upstream collection's own README and AGENTS.md, fetched 2026-12-11;
- the same filter column, `event_code`, which exists on the upstream table
  (confirmed by reading its `table:columns` at build time, not assumed);
- the rule that `damage_class` is carried verbatim. The upstream's own
  README states plainly that there is no single UNOSAT-wide damage-class
  code list and that labels are not normalized across events or exports.
  This module decodes nothing and invents no scheme; see `build_slice()`.

Only `bbox` is dropped from the upstream's 14 columns. It is the upstream's
own GeoParquet covering-bbox struct; `osintcommon.gpio_sort` writes a fresh
one sized to each slice's own extent, so carrying the upstream's copy
forward would be a second, larger, and wrong covering box.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import duckdb  # noqa: E402

import osintcommon as mc  # noqa: E402

UPSTREAM_COLLECTION_URL = (
    "https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/collection.json"
)

# table:columns for both slices. Descriptions are attested from the upstream
# collection's own README.md and AGENTS.md
# (https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/),
# fetched 2026-12-11, not invented. `bbox`, the upstream's 14th column, is
# left out here: see the module docstring.
COLUMNS: list[dict] = [
    {"name": "event", "type": "varchar",
     "description": ("The upstream event subcatalog id this row's assessment "
                      "belongs to, for example ce20231007pse. From the upstream "
                      "combined collection's own 'event' column.")},
    {"name": "event_code", "type": "varchar",
     "description": ("UNOSAT's own event code for the complex emergency this "
                      "row's assessment covers, for example CE20231007PSE. "
                      "This is the column this slice is filtered on; see "
                      "AGENTS.md for the exact filter.")},
    {"name": "collection", "type": "varchar",
     "description": ("The upstream per-event collection id that is this "
                      "row's true source, for example "
                      "ce20231007pse-damage-sites. For a source column's "
                      "exact production, look up this id in the upstream "
                      "UNOSAT Portolan catalog "
                      "(https://data.source.coop/portolan-mirrors/unosat/).")},
    {"name": "source_layer", "type": "varchar",
     "description": "The original layer name within source_file, as UNOSAT published it."},
    {"name": "source_file", "type": "varchar",
     "description": "The original HDX source file name this row came from."},
    {"name": "license", "type": "varchar",
     "description": ("The license of this row's own HDX dataset, kept per "
                      "row because the upstream combined table mixes rows "
                      "from differently licensed HDX datasets of the same "
                      "event. See the collection's license notice for the "
                      "distinct values this slice carries.")},
    {"name": "damage_class", "type": "varchar",
     "description": ("The decoded damage-class label: read from the source "
                      "geodatabase domain where one exists, else the raw "
                      "text label. Carried verbatim, not normalized. "
                      "UNOSAT's domains and text exports spell the same "
                      "class differently across events and exports (for "
                      "example 'Moderate Damage' and 'Moderately damaged' "
                      "both carry code 3 in this slice). Null where the "
                      "source held a numeric code with no domain to decode "
                      "it. See the README's 'Damage classes' section for "
                      "every distinct value this slice carries, with counts.")},
    {"name": "damage_class_code", "type": "varchar",
     "description": ("The raw damage-class code, as text, before decoding. "
                      "Not comparable across events: UNOSAT numbers classes "
                      "differently from one event's domain to the next.")},
    {"name": "damage_class_label", "type": "varchar",
     "description": ("*Derived.* One label per `damage_class_code`, so a "
                      "style and a legend show one entry a class. UNOSAT "
                      "spells the same class several ways, and "
                      "'Moderate Damage' and 'Moderately damaged' both "
                      "carry code 3. This column holds the most common "
                      "spelling for the code in this slice, in title case. "
                      "The label is chosen from the spellings that this "
                      "slice carries, not from a map of UNOSAT's codes, "
                      "because UNOSAT numbers classes differently from one "
                      "event to the next. It merges no classes. Group on "
                      "this column for a chart. Read `damage_class` for the "
                      "producer's own words. Null where `damage_class` is "
                      "null.")},
    {"name": "sensor_date", "type": "date",
     "description": "Date of the satellite image the assessment is based on."},
    {"name": "sensor", "type": "varchar",
     "description": "Satellite sensor or platform that acquired the image, for example WorldView-3."},
    {"name": "confidence", "type": "varchar",
     "description": ("The analyst's confidence in the damage call, for "
                      "example Very High, Medium or Uncertain.")},
    {"name": "assessment_epoch", "type": "integer",
     "description": ("Which epoch of a wide multi-epoch layer this row's "
                      "class, date, sensor and confidence came from. 1 means "
                      "the layer's unnumbered base columns. Null for an "
                      "ordinary single-epoch layer.")},
    {"name": "geometry", "type": "geometry",
     "description": ("Point location of the assessed structure or site, as "
                      "MultiPoint in CRS84 (longitude, latitude), carried "
                      "from the upstream slice with no further geocoding. "
                      "The upstream states this geometry as EPSG:4326, 2D, "
                      "not repaired.")},
]


def fetch_upstream(*, force: bool = False) -> dict:
    """The upstream combined/damage-sites collection, plus its data asset URL.

    Reads the upstream's own STAC rather than hardcoding a file list
    (BUILDER_BRIEF "Slices of other Portolan catalogs"). This collection has
    no `item` links: it is a single-file collection, not Hive-partitioned
    (confirmed by reading its `links`; it carries only `root`, `parent`,
    `license`, `via`, `agents`, `describedby`, `pmtiles`, and the navigation
    links `make_catalog.py`/`write_collection` also add — no `rel: item`).
    """
    up = mc.upstream_collection(UPSTREAM_COLLECTION_URL, force=force)
    coll = up["collection"]
    base = UPSTREAM_COLLECTION_URL.rsplit("/", 1)[0]
    href = coll["assets"]["damage-sites"]["href"]
    up["data_url"] = f"{base}/{href.removeprefix('./')}"
    return up


def build_slice(collection_id: str, event_codes: list[str]) -> dict:
    """Filter the upstream `damage-sites.parquet` to `event_codes` and publish it.

    Filters in the DuckDB query itself, over HTTP, so the ~50 MB upstream
    file (5,916,005 rows catalog-wide) is never downloaded whole, only the
    matching row groups are read (docs/BUILDER_BRIEF.md "Slices of other
    Portolan catalogs", and the maintainer's low-disk note in AGENTS.md
    "Environment notes").
    """
    up = fetch_upstream()
    codes_sql = ", ".join(f"'{c}'" for c in event_codes)

    con = duckdb.connect()
    con.execute("SET enable_progress_bar=false; INSTALL spatial; LOAD spatial; "
                "INSTALL httpfs; LOAD httpfs;")

    tmp = mc.tmp_dir(collection_id)
    unsorted = tmp / f"{collection_id}-unsorted.parquet"
    # One label a code, picked from the spellings this slice carries. The
    # modal spelling wins, and the row count breaks a tie, then the label
    # itself, so the result does not change between runs. UNOSAT numbers
    # classes differently from one event to the next, so a hardcoded map of
    # its codes would be wrong for a slice this catalog has not built yet.
    con.execute(f"""
        CREATE OR REPLACE TEMP TABLE class_label AS
        WITH spellings AS (
            SELECT damage_class_code AS code,
                   damage_class AS label,
                   count(*) AS n
            FROM read_parquet('{up["data_url"]}')
            WHERE event_code IN ({codes_sql}) AND damage_class IS NOT NULL
            GROUP BY 1, 2
        ), ranked AS (
            SELECT code, label, n,
                   row_number() OVER (
                       PARTITION BY code ORDER BY n DESC, label ASC) AS rk
            FROM spellings
        )
        SELECT code, label AS canonical FROM ranked WHERE rk = 1
    """)
    labels = con.execute(
        "SELECT code, canonical FROM class_label ORDER BY code").fetchall()
    mc.log(collection_id,
           "damage_class_label: " + ", ".join(f"{c}={l}" for c, l in labels))

    con.execute(f"""
        COPY (
            SELECT d.* EXCLUDE (bbox),
                   CASE WHEN d.damage_class IS NULL THEN NULL
                        ELSE c.canonical END AS damage_class_label
            FROM read_parquet('{up["data_url"]}') d
            LEFT JOIN class_label c ON c.code = d.damage_class_code
            WHERE d.event_code IN ({codes_sql})
        ) TO '{unsorted}' (FORMAT parquet)
    """)

    out_dir = mc.publish_dir(collection_id)
    out_dir.mkdir(parents=True, exist_ok=True)
    final = out_dir / f"{collection_id}.parquet"
    check = mc.gpio_sort(unsorted, final)
    unsorted.unlink(missing_ok=True)
    con.close()

    return {"path": final, "upstream": up, "event_codes": event_codes, "check": check}


def profile(path: Path) -> dict:
    """Every number a slice's README and AGENTS.md quote, from one DuckDB pass."""
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n,
               count(geometry) AS with_geom,
               sum(CASE WHEN ST_NPoints(geometry) = 0 THEN 1 ELSE 0 END) AS empty_geom,
               count(DISTINCT event_code) AS n_events,
               count(DISTINCT source_layer) AS n_layers,
               min(sensor_date) AS min_date,
               max(sensor_date) AS max_date,
               min(assessment_epoch) AS min_epoch,
               max(assessment_epoch) AS max_epoch,
               count(DISTINCT assessment_epoch) AS n_epochs
        FROM ({q})""").fetchone()
    bbox = con.execute(f"""
        SELECT min(ST_XMin(geometry)), min(ST_YMin(geometry)),
               max(ST_XMax(geometry)), max(ST_YMax(geometry))
        FROM ({q}) WHERE geometry IS NOT NULL AND ST_NPoints(geometry) > 0""").fetchone()
    by_event = con.execute(f"""
        SELECT event_code, event, license, count(*) AS n
        FROM ({q}) GROUP BY ALL ORDER BY event_code, n DESC""").fetchall()
    by_license = con.execute(f"""
        SELECT license, count(*) AS n FROM ({q}) GROUP BY ALL ORDER BY n DESC""").fetchall()
    damage_class = con.execute(f"""
        SELECT damage_class, damage_class_code, count(*) AS n
        FROM ({q}) GROUP BY ALL ORDER BY n DESC""").fetchall()
    sensor = con.execute(f"""
        SELECT sensor, count(*) AS n FROM ({q}) GROUP BY ALL ORDER BY n DESC""").fetchall()
    confidence = con.execute(f"""
        SELECT confidence, count(*) AS n FROM ({q}) GROUP BY ALL ORDER BY n DESC""").fetchall()
    con.close()
    return {
        "n": row[0], "with_geom": row[1], "empty_geom": row[2],
        "n_events": row[3], "n_layers": row[4],
        "min_date": row[5], "max_date": row[6],
        "min_epoch": row[7], "max_epoch": row[8], "n_epochs": row[9],
        "bbox": list(bbox), "by_event": by_event, "by_license": by_license,
        "damage_class": damage_class, "sensor": sensor, "confidence": confidence,
    }

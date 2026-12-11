#!/usr/bin/env python3
"""damage-assessments/unosat-syria-damage: UNOSAT satellite damage assessment, Syria.

A `mode: slice` of the upstream Portolan UNOSAT Rapid Mapping Archive's
`combined/damage-sites` collection
(https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/collection.json).
This catalog does not re-mirror UNOSAT's data: the upstream already holds it.
This builder reads the upstream GeoParquet over HTTP with DuckDB, keeps only
the rows for UNOSAT's event code for the Syrian civil war complex emergency
that began 4 June 2013, and writes the matching rows as this slice's own
file. See docs/BUILDER_BRIEF.md "Slices of other Portolan catalogs" and
AGENTS.md "Three collection modes".

Rights: share-alike (CC BY-SA only), carried from the upstream's own per-row
`license` column. The upstream subcatalog also publishes this event's
damage-sites under CC-BY-NC-SA-3.0 (a separate collection,
`ce20130604syr-damage-sites-cc_by_nc_sa_3_0-epsg_4326`) and 2 open
damage-area polygon collections; `combined/damage-sites` already excludes the
NC-SA variant, and this slice is a points-only slice matching this entry's
own `geometry: point`, so the damage-area polygons are not carried here (see
the README "Quirks"). See docs/HANDOFF.md and
tools/sources.d/damage-assessments.json.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import osintcommon as mc  # noqa: E402
import unosat_common as uc  # noqa: E402
import osint_styles as st  # noqa: E402

CID = "unosat-syria-damage"

# UNOSAT's own event code for the Syrian civil war complex emergency that
# began 4 June 2013, as carried in the upstream combined/damage-sites table.
EVENT_CODES = ["CE20130604SYR"]

# Severity order for the damage_class_label style, darkest first. Shared
# reasoning with build_unosat-gaza-damage.py and build_unosat-ukraine-damage.py's
# own copies of the same list (each file is a separate builder and cannot
# import another, so the list is kept here too). The brief fixes the 2 ends:
# Destroyed is darkest, Possible Damage is lightest.
DAMAGE_SEVERITY_ORDER = [
    "Destroyed",
    "Impact Crater (Damage to Road)",
    "Impact Crater (Damage to Field)",
    "Severe Damage",
    "Moderate Damage",
    "Possible Damage",
    "Possible Damage from adjacent impact, debris",
    "No Visible Damage",
]

# Confidence order for the confidence style, most confident (darkest) first.
CONFIDENCE_ORDER = ["Very High", "Medium", "Uncertain"]

# Properties the tiles carry. Keep this small: every property is copied into
# every tile. These are exactly the fields the 5 styles paint by. Like
# Ukraine, this slice holds 1 event code, so a popup needs no event_code.
TILE_PROPS = ["damage_class_label", "sensor_date", "assessment_epoch",
              "confidence", "sensor"]


def tile(parquet: Path, pmtiles: Path, p: dict) -> dict:
    """Tile the points. osintcommon applies the catalog's point defaults."""
    t = mc.tylertoo(
        parquet, pmtiles, layer=CID,
        name="UNOSAT damage assessment: Syria",
        description=(f"{p['n']} UNOSAT satellite damage-assessment points "
                      f"in Syria, {p['min_date']} to {p['max_date']}"),
        attribution=mc.entry(CID).get("attribution") or "UNITAR-UNOSAT",
        include=TILE_PROPS)
    mc.log(CID, f"pmtiles {pmtiles.stat().st_size:,} bytes "
                f"z{t['zmin']}-{t['zmax']}, largest tile {t['max_tile_bytes']:,} bytes")
    return t


def write_styles(parquet: Path, pmtiles: Path) -> list[dict]:
    """5 styles. Every class list and every band comes from the built file.

    tests/test_styles.py fails a match that lists a class no row holds, so
    osint_styles.classes() reads the data instead of guessing. The group's
    hue is a red ramp only (docs/style-checkpoint.md "Palette"), so every
    style here, not only the default, is a shade of that same red ramp.
    """
    cdir = mc.catalog_dir(CID)
    attribution = mc.entry(CID).get("attribution") or "UNITAR-UNOSAT"

    def doc(name, layers):
        return mc.style_doc(CID, pmtiles.name, name, layers, attribution)

    # Damage class, on the label, not the raw damage_class. damage_class_label
    # is null for some rows (not assessed); those fall back to grey.
    present_labels = [v for v, _ in st.classes(parquet, "damage_class_label")]
    label_order = [lbl for lbl in DAMAGE_SEVERITY_ORDER if lbl in present_labels]
    label_colors = list(reversed(st.ramp(CID, len(label_order))))
    damage_pairs = list(zip(label_order, label_colors))

    # Sensor image date. Colour by the exact capture date, oldest lightest to
    # newest darkest.
    dates = sorted(v for v, _ in st.classes(parquet, "sensor_date"))
    date_pairs = list(zip([d.isoformat() for d in dates], st.ramp(CID, len(dates))))

    # Assessment epoch. Ordered by epoch number, which is not a chronology
    # (see AGENTS.md "Quirks that change a query"). Lower epoch is lighter.
    epochs = sorted(int(v) for v, _ in st.classes(parquet, "assessment_epoch"))
    epoch_pairs = list(zip(epochs, st.ramp(CID, len(epochs))))

    # Confidence. Most confident is darkest.
    present_conf = [v for v, _ in st.classes(parquet, "confidence")]
    conf_order = [c for c in CONFIDENCE_ORDER if c in present_conf]
    conf_pairs = list(zip(conf_order, reversed(st.ramp(CID, len(conf_order)))))

    # Sensor. A nominal category with no severity order, so this orders by
    # row count instead, most-used sensor darkest.
    sensor_vals = [v for v, _ in st.classes(parquet, "sensor")]
    sensor_pairs = list(zip(sensor_vals, reversed(st.ramp(CID, len(sensor_vals)))))

    styles = {
        "damage-class.json": doc(
            "Damage class",
            st.circles(CID, mc.match("damage_class_label", damage_pairs),
                        layer_id="damage-class")),
        "sensor-date.json": doc(
            "Sensor image date",
            st.circles(CID, mc.match("sensor_date", date_pairs),
                        layer_id="sensor-date")),
        "assessment-epoch.json": doc(
            "Assessment epoch",
            st.circles(CID, mc.match("assessment_epoch", epoch_pairs),
                        layer_id="assessment-epoch")),
        "confidence.json": doc(
            "Confidence",
            st.circles(CID, mc.match("confidence", conf_pairs),
                        layer_id="confidence")),
        "sensor.json": doc(
            "Sensor",
            st.circles(CID, mc.match("sensor", sensor_pairs),
                        layer_id="sensor")),
    }
    mc.write_style_files(cdir, styles)
    # write_collection() calls polish_styles() and style_asset() itself, so
    # this returns the metadata it asks for, not a finished asset.

    titles = {
        "damage-class.json": ("Damage class", True,
                               "Colour by `damage_class_label`, darkest for "
                               "Destroyed and lightest for Possible Damage. "
                               "The default: severity is the first question "
                               "a reader asks of a damage assessment. Rows "
                               "with no label (not assessed) fall back to "
                               "grey."),
        "sensor-date.json": ("Sensor image date", False,
                              "Colour by the exact date of the satellite "
                              "image, oldest lightest to newest darkest. "
                              "This slice spans the whole 2013-2018 UNOSAT "
                              "coverage of the event, so dates separate "
                              "well."),
        "assessment-epoch.json": ("Assessment epoch", False,
                                   "Colour by `assessment_epoch`."),
        "confidence.json": ("Confidence", False,
                             "Colour by the analyst's confidence in the "
                             "damage call, darkest for Very High."),
        "sensor.json": ("Sensor", False,
                         "Colour by the satellite sensor that took the "
                         "image."),
    }
    return [{"file": fn, "title": ttl, "default": dflt, "description": desc}
            for fn, (ttl, dflt, desc) in titles.items()]


def rel(cid: str) -> str:
    return mc.browser_url(f"{mc.coll_path(cid)}/collection.json")


def main() -> int:
    built = uc.build_slice(CID, EVENT_CODES)
    up = built["upstream"]
    p = uc.profile(built["path"])
    mc.log(CID, f"{p['n']} rows, {p['n'] - p['empty_geom']} positioned, "
                f"{p['n_layers']} source layers")

    located = p["n"] - p["empty_geom"]
    by_event_md = "\n".join(
        f"| `{code}` | {event} | {lic} | {n:,} |" for code, event, lic, n in p["by_event"])
    by_license_md = "\n".join(f"| {lic} | {n:,} |" for lic, n in p["by_license"])
    damage_md = "\n".join(
        f"| {dc if dc is not None else '*(null)*'} | {code if code is not None else '*(null)*'} | {n:,} |"
        for dc, code, n in p["damage_class"])
    sensor_md = "\n".join(f"| {s or '*(null)*'} | {n:,} |" for s, n in p["sensor"])
    confidence_md = "\n".join(f"| {c or '*(null)*'} | {n:,} |" for c, n in p["confidence"])

    pmtiles = built["path"].with_suffix(".pmtiles")
    tiles = tile(built["path"], pmtiles, p)
    styles = write_styles(built["path"], pmtiles)

    mc.write_collection(
        collection_id=CID,
        title="UNOSAT damage assessment: Syria",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"A slice of the upstream Portolan [UNOSAT Rapid Mapping Archive]"
            f"(https://source.coop/portolan-mirrors/unosat)'s "
            f"[combined/damage-sites]({uc.UPSTREAM_COLLECTION_URL}) "
            f"collection, filtered to UNOSAT's event code for the Syrian "
            f"civil war complex emergency that began 4 June 2013, "
            f"`{EVENT_CODES[0]}`. {p['n']} damage-assessment points from "
            f"{p['n_layers']} source layers, of which {located} carry a "
            f"position. Every row's `damage_class` is carried exactly as the "
            f"upstream decoded it; UNOSAT states plainly that it does not "
            f"normalize these labels across events, and this catalog does "
            f"not invent a scheme either. Positions are as UNOSAT published "
            f"them, from satellite imagery, and this catalog has not "
            f"verified any of them."
        ),
        keywords=["damage assessment", "satellite imagery", "Syria",
                  "civil war", "UNOSAT", "humanitarian", "conflict",
                  mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=(f"{p['min_date']}T00:00:00Z", f"{p['max_date']}T00:00:00Z"),
        row_count=p["n"],
        columns=uc.COLUMNS,
        data_path=built["path"],
        data_title=f"UNOSAT Syria damage assessment ({p['n']} rows)",
        pmtiles_path=pmtiles,
        pmtiles_title=f"UNOSAT Syria damage assessment, vector tiles (z{tiles['zmin']}-{tiles['zmax']})",
        styles=styles,
        primary_geometry="geometry",
        extra_links=[mc.derived_from_link(
            uc.UPSTREAM_COLLECTION_URL,
            "UNOSAT damage sites, all events (upstream Portolan collection)")],
        extra_fields={
            "processing_notes": (
                f"Slice of the upstream Portolan collection {uc.UPSTREAM_COLLECTION_URL} "
                f"(upstream id {up['id']!r}, upstream `updated` {up['updated']}). "
                f"Filter: WHERE event_code = {EVENT_CODES[0]!r} against the upstream's "
                f"combined/damage-sites GeoParquet, read over HTTP; no other row, column "
                f"or value change, except that the upstream's own covering `bbox` struct "
                f"column is dropped and replaced by this file's own Hilbert-sort bbox "
                f"column. The whole upstream table (5,916,005 rows catalog-wide) was "
                f"never downloaded: only the matching row groups were read. Built as a "
                f"points-only slice, matching this entry's own `geometry: point`; the "
                f"upstream subcatalog's 2 open damage-area polygon collections for this "
                f"event are not carried here (see README 'Quirks')."
            ),
        },
    )

    body = f"""## What this is a slice of

This is a filtered slice of the upstream Portolan [UNOSAT Rapid Mapping
Archive](https://source.coop/portolan-mirrors/unosat)'s
[`combined/damage-sites`]({uc.UPSTREAM_COLLECTION_URL}) collection, which
UNOSAT and the Portolan Mirrors host already publish in full. This
collection never replaces it: it carries only the Syria rows, for a reader
who wants the Syria damage assessment without the other 118 UNOSAT events in
the combined table.

## What a row is

One row is one structure or site UNOSAT's imagery analysts assessed from a
satellite image, in Syria's UNOSAT complex emergency that began 4 June 2013.

## Coverage

| Measure | Value |
|---|---|
| Rows | {p['n']:,} |
| With a position | {located:,} |
| Source layers | {p['n_layers']} |
| Sensor image dates | {p['min_date']} to {p['max_date']} |
| Assessment epochs | {p['min_epoch']} to {p['max_epoch']} ({p['n_epochs']} distinct) |

Rows by UNOSAT event code:

| Event code | Event | License | Rows |
|---|---|---|---:|
{by_event_md}

Rows by license:

| License | Rows |
|---|---:|
{by_license_md}

## Damage classes

**Carried verbatim, not normalized.** UNOSAT's own documentation for the
upstream combined table states plainly that there is no single UNOSAT-wide
damage-class code list, and that class labels are not normalized across
events or exports. This collection does not decode, normalize or invent a
scheme on top of what the upstream already decoded. Every distinct
`damage_class` and `damage_class_code` pair this slice carries, with its row
count:

| damage_class | damage_class_code | Rows |
|---|---|---:|
{damage_md}

## Sensor and confidence

| Sensor | Rows |
|---|---:|
{sensor_md}

| Confidence | Rows |
|---|---:|
{confidence_md}

## Quirks

- **Geometry is MultiPoint, not Point.** The upstream carries every row as a
  MultiPoint, even where it holds a single location.
- **`license` is per row, not per collection.** This slice is entirely
  CC-BY-SA; the upstream combined table mixes licenses across its 119
  events, and leaves out this event's CC-BY-NC-SA-3.0 damage-sites variant
  (a separate upstream collection,
  `ce20130604syr-damage-sites-cc_by_nc_sa_3_0-epsg_4326`) entirely.
- **`assessment_epoch` is not a date.** It records which epoch of a
  multi-sensor-visit layer a row's class, date, sensor and confidence came
  from (1 = the layer's unnumbered base columns), not a sequence a reader
  can treat as "epoch 1 happened before epoch 2" across different source
  layers.
- **No damage-area polygons.** UNOSAT also publishes two open Syria
  damage-area polygon collections for this event
  (`ce20130604syr-damage-areas-cc_by_4_0` and
  `ce20130604syr-damage-areas-cc_by_sa`). They are not in this slice: this
  entry is a points-only slice, matching its own registry `geometry: point`,
  and each polygon collection is a much larger, raw ArcGIS export, unlike
  the clean, shared schema `combined/damage-sites` gives every event. See
  the registry entry (`tools/sources.d/damage-assessments.json`) for the
  lead. UNOSAT's shelters and shelter-areas layers for this event are out of
  scope for a damage collection and are not in this slice either.

## What this must not be used for

Do not use this collection to target anything or anyone. Every position is
a satellite-identified structure or site in an active conflict zone, as
UNOSAT's analysts assessed it from imagery; this catalog has not verified
any position or damage call. Do not geocode anything in this collection more
precisely than UNOSAT already did.

## Licence

{mc.license_notice(CID)}

## Where to fix the data

A UNOSAT assessment error belongs with UNOSAT's own data team, through
[data.humdata.org/organization/unosat](https://data.humdata.org/organization/unosat).
A filtering, format or conversion error in this slice, or in the upstream
Portolan mirror it reads, belongs in [an issue]({mc.REPO}/issues) on this
repository, or on the [upstream mirror's own issue tracker]
(https://github.com/portolan-mirrors/unosat/issues).
"""
    mc.write_readme(CID, body)

    data_url = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    agents = f"""# unosat-syria-damage

This collection is a `mode: slice` of the upstream Portolan collection
{uc.UPSTREAM_COLLECTION_URL} (upstream id `{up['id']}`, upstream `updated`
{up['updated']}). Rebuild or widen it by reading the upstream's own STAC,
not by hardcoding a file list: `tools/collections/unosat_common.py`'s
`fetch_upstream()` does this.

## Keys

- No single-column primary key. `event_code` plus `source_layer` plus the
  row's position within that layer identifies a row, but the upstream does
  not publish a row id.
- `event_code` is UNOSAT's own event code; this slice holds only
  `{EVENT_CODES[0]}`.
- `collection` names the exact upstream per-event, per-license collection a
  row came from. Look it up at
  `https://data.source.coop/portolan-mirrors/unosat/complex-emergencies/ce20130604syr/<collection>/collection.json`
  for that source's own, uncombined metadata.

## CRS and geometry

Geometry is MultiPoint in CRS84 (longitude, latitude), carried from the
upstream with no further geocoding. The file is GeoParquet 2.0,
Hilbert-sorted, with a bbox covering column.

## Quirks that change a query

- `damage_class` is not normalized across events or exports. Group on
  `damage_class` within this one `event_code`, not across this catalog's
  UNOSAT slices.
- `assessment_epoch` is not a date and not comparable across source layers.
- `license` is per row: this slice happens to be entirely CC-BY-SA.

## Recipes

Every query that needs the spatial extension loads it in its own fence, per
AGENTS.md: a lone `INSTALL spatial; LOAD spatial;` fence runs with no
query, so it returns no rows and fails the doc-query gate.

Reproduce every number in the README:

```sql
INSTALL spatial; LOAD spatial;
SELECT count(*) AS rows,
       sum(CASE WHEN ST_NPoints(geometry) = 0 THEN 1 ELSE 0 END) AS empty_geom,
       count(DISTINCT source_layer) AS layers,
       min(sensor_date) AS min_date,
       max(sensor_date) AS max_date
FROM read_parquet('{data_url}');
```

Rows by license, as the README's table does:

```sql
SELECT license, count(*) AS rows
FROM read_parquet('{data_url}')
GROUP BY ALL ORDER BY rows DESC;
```

Join this slice to `conflict-events/ucdp-candidate`, already built in this
catalog, to answer the catalog's founding question for Syria: which
recorded conflict events sit near an assessed damage site. A degree-box
prefilter keeps this cheap (per AGENTS.md "duckdb-spatial limits":
`ST_DWithin` and the `*_Spheroid` functions are unusable or NaN here, so
this uses a plain coordinate-range prefilter instead of an unindexed
`ST_Intersects` over the full {p['n']:,}-row table):

```sql
INSTALL spatial; LOAD spatial;
SELECT u.event_id, u.event_date, count(*) AS nearby_damage_points
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/ucdp-candidate.parquet') u
JOIN read_parquet('{data_url}') d
  ON u.iso3 = 'SYR'
  AND ST_XMin(d.geometry) BETWEEN ST_X(u.geometry) - 0.05 AND ST_X(u.geometry) + 0.05
  AND ST_YMin(d.geometry) BETWEEN ST_Y(u.geometry) - 0.05 AND ST_Y(u.geometry) + 0.05
GROUP BY ALL
ORDER BY nearby_damage_points DESC
LIMIT 10;
```

`ucdp-candidate` is UCDP's rolling near-real-time release and only carries
recent months, so a matched row is recent frontline activity near a site
this slice assessed years earlier, not a report from the same week.

The upstream UNOSAT subcatalog also publishes two Syria damage-area polygon
collections this slice does not carry (see "Quirks" above);
`ST_Intersects` against them over the full {p['n']:,}-row table is correct
but slow without a spatial index, so it is not given as a tested recipe
here.

Label lon/lat geometry `'OGC:CRS84'` in `ST_Transform`, never `'EPSG:4326'`,
which swaps the axes.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

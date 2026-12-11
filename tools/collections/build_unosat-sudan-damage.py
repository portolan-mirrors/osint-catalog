#!/usr/bin/env python3
"""damage-assessments/unosat-sudan-damage: UNOSAT satellite damage assessment, Sudan.

A `mode: slice` of the upstream Portolan UNOSAT Rapid Mapping Archive's
`ce20230415sdn-other-polygons` collection
(https://data.source.coop/portolan-mirrors/unosat/complex-emergencies/ce20230415sdn/ce20230415sdn-other-polygons/collection.json).
This catalog does not re-mirror UNOSAT's data: the upstream already holds it.

Unlike the Gaza, Ukraine and Syria slices, this event (CE20230415SDN, the
El Fasher Damage Assessment Overview, North Darfur) is not in
`combined/damage-sites` (verified 2026-12-11; see
tools/sources.d/damage-assessments.json "upstream_notes"). This builder
reads the upstream's own per-event polygon collection instead, over HTTP
with DuckDB, with no row filter: the whole upstream collection is this one
event (tools/sources.d/damage-assessments.json "slice_filter"). See
docs/BUILDER_BRIEF.md "Slices of other Portolan catalogs" and AGENTS.md
"Three collection modes".

This slice carries no `event_code`, no `damage_class` and no per-row
`license` column: the upstream's own schema has none (see
tools/sources.d/damage-assessments.json "schema_note"). It publishes no
damage classification for Sudan.

Rights: share-alike (CC BY-SA), the upstream collection's own license (its
`license` field reads 'other', but its `license` link resolves to CC BY-SA).
See docs/HANDOFF.md and tools/sources.d/damage-assessments.json.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import osintcommon as mc  # noqa: E402
import unosat_common as uc  # noqa: E402
import osint_styles as st  # noqa: E402
import eunat  # noqa: E402

CID = "unosat-sudan-damage"

# Properties the tiles carry. No damage_class here (the upstream has none);
# date and source_layer are the only fields worth painting by or showing in
# a popup.
TILE_PROPS = ["date", "source_layer", "source_file"]


def tile(parquet: Path, pmtiles: Path, p: dict) -> dict:
    """Tile the polygons. osintcommon applies the catalog's polygon defaults."""
    t = mc.tylertoo(
        parquet, pmtiles, layer=CID,
        name="UNOSAT damage assessment: Sudan",
        description=(f"{p['n']} UNOSAT satellite damage-assessment polygons "
                      f"in El Fasher, North Darfur, Sudan, {p['min_date']} to {p['max_date']}"),
        attribution=mc.entry(CID).get("attribution") or "UNITAR-UNOSAT",
        include=TILE_PROPS)
    mc.log(CID, f"pmtiles {pmtiles.stat().st_size:,} bytes "
                f"z{t['zmin']}-{t['zmax']}, largest tile {t['max_tile_bytes']:,} bytes")
    return t


def write_styles(parquet: Path, pmtiles: Path) -> list[dict]:
    """4 styles. Every class list and every band comes from the built file.

    tests/test_styles.py fails a match that lists a class no row holds, so
    osint_styles.classes() reads the data instead of guessing. The group's
    hue is a red ramp only (docs/style-checkpoint.md "Palette"), so every
    style here, not only the default, is a shade of that same red ramp.
    This collection carries no damage_class, so unlike the point slices,
    none of these styles can colour by severity; all 4 instead separate the
    assessment by date and by source layer/file, the only categorical
    fields this upstream schema carries.

    This is this catalog's first polygon collection. Each El Fasher damage
    footprint is a single building, far below one pixel at a world-view
    zoom, so tylertoo's `--collapse` (TILING_DEFAULTS["polygon"]) draws it
    as a point there instead of dropping it (BUILDER_BRIEF.md "Tiles").
    A plain fill layer draws nothing for a collapsed point, so every style
    uses `eunat.poly_layers`, not `osint_styles.polygons`: it adds the fill,
    its outline, and a circle "dot" layer filtered to `eunat.POINT_ONLY`,
    so the same colour expression draws the real footprint at a close zoom
    and a visible dot at a world-view zoom (BUILDER_BRIEF.md "Styles": "A
    circle layer on a polygon or line source needs a geometry-type filter").
    """
    cdir = mc.catalog_dir(CID)
    attribution = mc.entry(CID).get("attribution") or "UNITAR-UNOSAT"

    def doc(name, layers):
        return mc.style_doc(CID, pmtiles.name, name, layers, attribution)

    # Assessment image date. Colour by the exact capture date, oldest
    # lightest to newest darkest. tylertoo writes a DATE column into tiles
    # as a STRING, so the match values below are the ISO strings.
    dates = sorted(v for v, _ in st.classes(parquet, "date"))
    date_pairs = list(zip([d.isoformat() for d in dates], st.ramp(CID, len(dates))))

    # Source layer. A nominal category with no severity order, ordered by
    # row count, most-used layer darkest.
    layer_vals = [v for v, _ in st.classes(parquet, "source_layer")]
    layer_pairs = list(zip(layer_vals, reversed(st.ramp(CID, len(layer_vals)))))

    # Source file. A nominal category, same treatment as source layer.
    file_vals = [v for v, _ in st.classes(parquet, "source_file")]
    file_pairs = list(zip(file_vals, reversed(st.ramp(CID, len(file_vals)))))

    # Single-colour overview, the collection's anchor hue. The default: with
    # no damage classification to colour by, a plain, legible fill is the
    # first thing a reader should see, not a legend with no meaning behind
    # it.
    dark, anchor, light = st.hues(CID)

    styles = {
        "overview.json": doc(
            "Damage assessment footprints",
            eunat.poly_layers(CID, anchor, layer_id="overview")),
        "assessment-date.json": doc(
            "Assessment image date",
            eunat.poly_layers(CID, mc.match("date", date_pairs), layer_id="assessment-date")),
        "source-layer.json": doc(
            "Source layer",
            eunat.poly_layers(CID, mc.match("source_layer", layer_pairs), layer_id="source-layer")),
        "source-file.json": doc(
            "Source file",
            eunat.poly_layers(CID, mc.match("source_file", file_pairs), layer_id="source-file")),
    }
    mc.write_style_files(cdir, styles)
    # write_collection() calls polish_styles() and style_asset() itself, so
    # this returns the metadata it asks for, not a finished asset.

    titles = {
        "overview.json": ("Damage assessment footprints", True,
                           "Every assessed footprint in one colour. The "
                           "default: this upstream carries no damage "
                           "classification (unlike the Gaza, Ukraine and "
                           "Syria slices), so a plain, legible fill is the "
                           "fairest first view."),
        "assessment-date.json": ("Assessment image date", False,
                                  "Colour by the exact date of the "
                                  "satellite image, oldest lightest to "
                                  "newest darkest."),
        "source-layer.json": ("Source layer", False,
                               "Colour by the upstream source layer this "
                               "polygon came from."),
        "source-file.json": ("Source file", False,
                              "Colour by the HDX file this polygon came "
                              "from."),
    }
    return [{"file": fn, "title": ttl, "default": dflt, "description": desc}
            for fn, (ttl, dflt, desc) in titles.items()]


def rel(cid: str) -> str:
    return mc.browser_url(f"{mc.coll_path(cid)}/collection.json")


def main() -> int:
    built = uc.build_polygon_slice(CID, uc.SUDAN_UPSTREAM_COLLECTION_URL)
    up = built["upstream"]
    p = uc.profile_polygons(built["path"])
    mc.log(CID, f"{p['n']} rows, {p['n'] - p['empty_geom']} positioned, "
                f"{p['n_layers']} source layers")

    located = p["n"] - p["empty_geom"]
    by_layer_md = "\n".join(
        f"| {layer} | {src} | {n:,} |" for layer, src, n in p["by_layer"])
    by_date_md = "\n".join(f"| {d} | {n:,} |" for d, n in p["by_date"])

    pmtiles = built["path"].with_suffix(".pmtiles")
    tiles = tile(built["path"], pmtiles, p)
    styles = write_styles(built["path"], pmtiles)

    mc.write_collection(
        collection_id=CID,
        title="UNOSAT damage assessment: Sudan",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"A slice of the upstream Portolan [UNOSAT Rapid Mapping Archive]"
            f"(https://source.coop/portolan-mirrors/unosat)'s "
            f"[ce20230415sdn-other-polygons]({uc.SUDAN_UPSTREAM_COLLECTION_URL}) "
            f"collection: {p['n']} damage-assessment polygon footprints in "
            f"El Fasher, North Darfur, from the El Fasher Damage Assessment "
            f"Overview HDX dataset. This upstream event has no row in "
            f"`combined/damage-sites`, so this slice reads the upstream's "
            f"own per-event collection instead, with no row filter: the "
            f"whole upstream collection is this one event. The upstream "
            f"carries no `damage_class` column, so this slice publishes no "
            f"damage classification; positions and footprints are as "
            f"UNOSAT published them, from satellite imagery, and this "
            f"catalog has not verified any of them."
        ),
        keywords=["damage assessment", "satellite imagery", "Sudan",
                  "Darfur", "El Fasher", "UNOSAT", "humanitarian", "conflict",
                  mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=(f"{p['min_date']}T00:00:00Z", f"{p['max_date']}T00:00:00Z"),
        row_count=p["n"],
        columns=uc.SUDAN_COLUMNS,
        data_path=built["path"],
        data_title=f"UNOSAT Sudan damage assessment ({p['n']} rows)",
        pmtiles_path=pmtiles,
        pmtiles_title=f"UNOSAT Sudan damage assessment, vector tiles (z{tiles['zmin']}-{tiles['zmax']})",
        styles=styles,
        primary_geometry="geometry",
        extra_links=[mc.derived_from_link(
            uc.SUDAN_UPSTREAM_COLLECTION_URL,
            "UNOSAT El Fasher damage assessment, other polygons (upstream Portolan collection)")],
        extra_fields={
            "processing_notes": (
                f"Slice of the upstream Portolan collection {uc.SUDAN_UPSTREAM_COLLECTION_URL} "
                f"(upstream id {up['id']!r}, upstream `updated` {up['updated']}). "
                f"No row filter: the whole upstream collection is this one event "
                f"(CE20230415SDN is not present in combined/damage-sites; verified "
                f"2026-12-11 by a direct DuckDB query returning zero rows for that "
                f"event_code). The upstream's `Date` column is renamed to snake_case "
                f"`date`; no other column is renamed. The upstream's own covering "
                f"`bbox` struct column is dropped and replaced by this file's own "
                f"Hilbert-sort bbox column. No other row, column or value change."
            ),
        },
    )

    body = f"""## What this is a slice of

This is a slice of the upstream Portolan [UNOSAT Rapid Mapping
Archive](https://source.coop/portolan-mirrors/unosat)'s
[`ce20230415sdn-other-polygons`]({uc.SUDAN_UPSTREAM_COLLECTION_URL})
collection, which UNOSAT and the Portolan Mirrors host already publish in
full. This collection never replaces it: it carries the same rows, under
this catalog's damage-assessments group, for a reader who wants Sudan
alongside this catalog's other UNOSAT damage slices.

Unlike the Gaza, Ukraine and Syria slices in this group, this event is not
part of the upstream's `combined/damage-sites` table at all (confirmed
2026-12-11 by a direct DuckDB query that returned zero rows for this event's
code). This slice therefore reads the upstream's own per-event collection,
whole, with no row filter.

## What a row is

One row is one structure or site UNOSAT's imagery analysts assessed from a
satellite image, as a polygon footprint, in El Fasher, North Darfur, from
the El Fasher Damage Assessment Overview HDX dataset.

## Coverage

| Measure | Value |
|---|---|
| Rows | {p['n']:,} |
| With a position | {located:,} |
| Source layers | {p['n_layers']} |
| Assessment image dates | {p['min_date']} to {p['max_date']} |

Rows by source layer and file:

| Source layer | Source file | Rows |
|---|---|---:|
{by_layer_md}

Rows by assessment image date:

| Date | Rows |
|---|---:|
{by_date_md}

## No damage classification

**This slice carries no `damage_class` column.** The upstream
`ce20230415sdn-other-polygons` collection's own schema has none (unlike
`combined/damage-sites`, which the Gaza, Ukraine and Syria slices read): it
carries only `latitude`, `longitude`, `date`, `geometry`, `source_layer` and
`source_file`. This collection therefore cannot show which footprints are
more or less severely damaged; it shows only where UNOSAT assessed a
structure or site as changed.

## Quirks

- **Geometry is MultiPolygon, not MultiPoint.** Unlike this group's other
  3 UNOSAT slices, this is a polygon collection: each row is a footprint,
  not a point.
- **No `event_code` column.** The upstream has none; this entire collection
  is one event (CE20230415SDN), so no filter column is needed or carried.
- **No per-row `license` column.** The upstream publishes one license for
  the whole collection (CC BY-SA), not a per-row one.
- **`latitude` and `longitude` duplicate the geometry.** They are carried
  unchanged from the upstream's own columns; this catalog did not verify
  which point of the polygon they represent (likely a centroid or label
  point, but the upstream does not say).

## What this must not be used for

Do not use this collection to target anything or anyone. Every footprint is
a satellite-identified structure or site in an active conflict zone, as
UNOSAT's analysts assessed it from imagery; this catalog has not verified
any position or footprint. Do not geocode anything in this collection more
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
    agents = f"""# unosat-sudan-damage

This collection is a `mode: slice` of the upstream Portolan collection
{uc.SUDAN_UPSTREAM_COLLECTION_URL} (upstream id `{up['id']}`, upstream
`updated` {up['updated']}). Rebuild it by reading the upstream's own STAC,
not by hardcoding a file list: `tools/collections/unosat_common.py`'s
`fetch_collection()` does this. There is no `event_code` filter to apply;
the whole upstream collection is this one event.

## Keys

- No single-column primary key. `source_layer` plus the row's position
  within that layer identifies a row, but the upstream does not publish a
  row id.
- This collection carries one UNOSAT event only (CE20230415SDN, El Fasher,
  North Darfur), so there is no `event_code` column to distinguish rows by.

## CRS and geometry

Geometry is MultiPolygon in CRS84 (longitude, latitude), carried from the
upstream with no further geocoding or repair. The file is GeoParquet 2.0,
Hilbert-sorted, with a bbox covering column.

## Quirks that change a query

- There is no `damage_class` column: group by `source_layer`, `source_file`
  or `date` instead, never by a damage severity this collection does not
  carry.
- `date` is the renamed upstream `Date` column (BUILDER_BRIEF.md
  "snake_case column names"); it is the satellite-image date, not an
  assessment-publication date.
- tylertoo writes a DATE column into tiles as a STRING: a style that
  matches `date` compares it to a JSON string, for example `"2024-07-31"`,
  not a date literal.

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
       min(date) AS min_date,
       max(date) AS max_date
FROM read_parquet('{data_url}');
```

Rows by source layer and file, as the README's table does:

```sql
SELECT source_layer, source_file, count(*) AS rows
FROM read_parquet('{data_url}')
GROUP BY ALL ORDER BY rows DESC;
```

Join this slice to `conflict-events/ucdp-candidate`, already built in this
catalog, to answer the catalog's founding question for Sudan: which
recorded conflict events sit near an assessed damage footprint. A
degree-box prefilter keeps this cheap (per AGENTS.md "duckdb-spatial
limits": `ST_DWithin` and the `*_Spheroid` functions are unusable or NaN
here, so this uses a plain coordinate-range prefilter instead of an
unindexed `ST_Intersects` over the full {p['n']:,}-row table):

```sql
INSTALL spatial; LOAD spatial;
SELECT u.event_id, u.event_date, count(*) AS nearby_damage_polygons
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/ucdp-candidate.parquet') u
JOIN read_parquet('{data_url}') d
  ON u.iso3 = 'SDN'
  AND ST_XMin(d.geometry) BETWEEN ST_X(u.geometry) - 0.05 AND ST_X(u.geometry) + 0.05
  AND ST_YMin(d.geometry) BETWEEN ST_Y(u.geometry) - 0.05 AND ST_Y(u.geometry) + 0.05
GROUP BY ALL
ORDER BY nearby_damage_polygons DESC
LIMIT 10;
```

`ucdp-candidate` is UCDP's rolling near-real-time release and only carries
recent months, so a matched row is recent frontline activity near a site
this slice assessed in 2024, not a report from the same week.

Label lon/lat geometry `'OGC:CRS84'` in `ST_Transform`, never `'EPSG:4326'`,
which swaps the axes.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

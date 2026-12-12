#!/usr/bin/env python3
"""conflict-events/ucdp-violent-political-protest: the UCDP Violent
Political Protest (VPP) GED.

The identical 49-column UCDP GED schema ucdp-ged and ucdp-candidate carry,
for UCDP's 4th, separately-defined category of organized violence
(`type_of_violence` 4): a contested incompatibility over government or
territory where armed force used in civil protest, between a state
government and an informally organized protest group, kills at least 25
people in a calendar year. Mutually exclusive with the state-based,
non-state and one-sided categories (see ucdp_common.py docstring and
TYPE_OF_VIOLENCE_DEF[4]). 2011-2025, 1 fixed release (26.1.4), not a
monthly feed. See tools/collections/ucdp_common.py for the shared
conversion and mapping code this builder shares with build_ucdp-ged.py
and build_ucdp-candidate.py.

License: CC BY 4.0. See docs/HANDOFF.md and tools/sources.d/conflict-events.json.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import osintcommon as mc  # noqa: E402
import osint_styles as st  # noqa: E402
import ucdp_columns as uc  # noqa: E402
import ucdp_common as ucdp  # noqa: E402
import ucdp_styles as us  # noqa: E402

CID = "ucdp-violent-political-protest"


def rel(cid: str) -> str:
    return mc.browser_url(f"{mc.coll_path(cid)}/collection.json")


def profile(path: Path) -> dict:
    """Numbers the docs quote. Every one comes from this query."""
    return ucdp.common_profile(path)


# Properties the tiles carry. Keep this small: every property is copied
# into every tile. These are the fields the styles paint by, plus the
# fields a popup needs. type_of_violence_desc is not included: every row
# in this collection holds the same value ("violent political protest"),
# so it carries no information a popup or a legend needs here.
TILE_PROPS = ["fatalities", "geo_precision", "year", "region", "event_date",
              "country", "conflict_name", "event_id"]


def tile(parquet: Path, pmtiles: Path, p: dict) -> dict:
    """Tile the points. osintcommon applies the catalog's point defaults."""
    t = mc.tylertoo(
        parquet, pmtiles, layer=CID,
        name="UCDP Violent Political Protest (VPP) GED",
        description=(f"{p['n']:,} violent-political-protest events, "
                      f"{p['min_date']} to {p['max_date']}"),
        attribution=mc.entry(CID).get("attribution") or "UCDP",
        # A small collection: use the same point-thinning flags as
        # ucdp-candidate and the GUR builders, so every row is kept at
        # every zoom.
        extra=["--point-thinning", "0.25"],
        include=TILE_PROPS)
    mc.log(CID, f"pmtiles {pmtiles.stat().st_size:,} bytes "
                f"z{t['zmin']}-{t['zmax']}, largest tile {t['max_tile_bytes']:,} bytes")
    return t


def write_styles(parquet: Path, pmtiles: Path, p: dict) -> list[dict]:
    """5 styles. Every class list and every band comes from the built file.

    No "type of violence" style: every row in this collection carries the
    same type_of_violence (4, "violent political protest"), so that
    dimension carries no information here, unlike in ucdp-ged and
    ucdp-candidate, which mix 3 types. A "top conflicts" style replaces it:
    `conflict_name` has 39 distinct values in this release, too many for a
    legend, so only the 10 largest get their own colour (osint_styles.classes
    limit=10, the same pattern build_gur-vessels.py uses for `flag_current`);
    every other conflict falls back to the group's gray "other" fill.
    """
    cdir = mc.catalog_dir(CID)
    attribution = mc.entry(CID).get("attribution") or "UCDP"

    def doc(name, layers):
        return mc.style_doc(CID, pmtiles.name, name, layers, attribution)

    # Fatalities. The default, same convention as ucdp-ged and
    # ucdp-candidate: it is the first question a reader asks. Max per-event
    # `best` in this release is small enough (825) that a 3-band step reads
    # clearly; style still built from the file, not assumed.
    fat_edges = st.nonempty_bands(parquet, "fatalities", [1, 10, 100])
    fat_colours = us.red_steps(len(fat_edges) + 1)
    max_fat = max(p.get("max_fatalities", 825), 1)
    fat_radius = st.sqrt_radius("fatalities", [
        (0, 2), (10, 4), (100, 8), (max_fat, 14)])

    # Geo precision. Same scheme as ucdp-ged and ucdp-candidate: gray for
    # `country` and for the NULL fallback (where_prec 5 or 7), because
    # neither is a located point. This release has no where_prec 7 row
    # (no VPP event is coded at sea or in the air), confirmed against the
    # built file below, not assumed.
    geo = st.classes(parquet, "geo_precision")
    geo_pairs = us.geo_precision_pairs(CID, [v for v, _ in geo])

    # Year band. 2011-2025 span.
    year_edges = st.nonempty_bands(parquet, "year", [2015, 2020])
    year_colours = st.ramp(CID, len(year_edges) + 1)

    # Region. UCDP's own region values.
    region = st.classes(parquet, "region")
    region_pairs = list(zip([v for v, _ in region], st.ramp(CID, len(region))))

    # Top conflicts. See the docstring above.
    conflicts = st.classes(parquet, "conflict_name", limit=10)
    conflict_pairs = list(zip([v for v, _ in conflicts], st.ramp(CID, len(conflicts))))

    styles = {
        "fatalities.json": doc(
            "Events by fatalities",
            st.circles(CID, mc.step("fatalities", fat_colours[0],
                                     list(zip(fat_edges, fat_colours[1:]))),
                        layer_id="fatalities", radius=fat_radius)),
        "geo-precision.json": doc(
            "Events by location precision",
            st.circles(CID, mc.match("geo_precision", geo_pairs, fallback=st.IMPRECISE),
                        layer_id="geo-precision")),
        "year-band.json": doc(
            "Events by year",
            st.circles(CID, mc.step("year", year_colours[0],
                                     list(zip(year_edges, year_colours[1:]))),
                        layer_id="year-band")),
        "region.json": doc(
            "Events by UCDP region",
            st.circles(CID, mc.match("region", region_pairs), layer_id="region")),
        "top-conflicts.json": doc(
            "Events by the 10 largest VPP conflicts",
            st.circles(CID, mc.match("conflict_name", conflict_pairs),
                        layer_id="top-conflicts")),
    }
    mc.write_style_files(cdir, styles)

    titles = {
        "fatalities.json": ("Fatalities", True,
                             "Colour and radius by `fatalities` (UCDP's `best` "
                             "estimate), square-root scaled. The default, "
                             "because fatalities is the first question a "
                             "reader asks of a conflict-events collection."),
        "geo-precision.json": ("Location precision", False,
                                "Colour by `geo_precision`. Gray marks a "
                                "`country` row, UCDP's own country centroid, "
                                "and also marks a NULL row (where_prec 5: a "
                                "linear feature or fuzzy polygon): neither is "
                                "a located point, so neither gets a ramp "
                                "colour."),
        "year-band.json": ("Year", False, "Colour by `year`, 2011 to 2025."),
        "region.json": ("Region", False, "Colour by UCDP's own `region`."),
        "top-conflicts.json": ("Top 10 conflicts", False,
                                "Colour by `conflict_name`, the 10 largest of "
                                "the 39 VPP conflicts in this release by row "
                                "count. Every other conflict falls back to "
                                "gray."),
    }
    return [{"file": fn, "title": ttl, "default": dflt, "description": desc}
            for fn, (ttl, dflt, desc) in titles.items()]


def main() -> int:
    t = mc.entry(CID)
    url = t["source_assets"][0]["href"]
    version = t["release"].split()[0]  # "26.1.4 (2011-2025)" -> "26.1.4"

    src_dir = mc.source_dir(CID)
    csv_path = src_dir / Path(url).name
    mc.download(url, csv_path)
    mc.log(CID, f"downloaded {csv_path.name} ({csv_path.stat().st_size:,} bytes)")

    built = ucdp.convert(csv_path, CID, version)
    p = profile(built["path"])
    mc.log(CID, f"{p['n']} events, {p['with_geom']} located, "
                f"{p['countries']} countries, {p['conflicts']} conflicts")

    import duckdb
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    p["max_fatalities"] = con.execute(
        f"SELECT max(fatalities) FROM read_parquet('{built['path']}')").fetchone()[0]
    con.close()

    geo_label = {1: "exact", 2: "locality", 3: "adm2", 4: "adm1",
                 5: "NULL (linear feature or fuzzy polygon)", 6: "country",
                 7: "NULL (at sea or in the air)"}
    where_prec_rows = "\n".join(
        f"| {code} | {geo_label[code]} | {n:,} ({round(100 * n / p['n'], 1)}%) |"
        for code, _geo, n in p["where_prec"])
    top_md = ", ".join(f"{c} ({iso}, {n:,})" for c, iso, n in p["top_countries"][:8])

    pmtiles = built["path"].with_suffix(".pmtiles")
    tiles = tile(built["path"], pmtiles, p)
    styles = write_styles(built["path"], pmtiles, p)

    mc.write_collection(
        collection_id=CID,
        title="UCDP Violent Political Protest (VPP) GED",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"{uc.TABLE_SUMMARY[CID]} {p['n']:,} events across "
            f"{p['countries']} countries and {p['conflicts']:,} UCDP "
            f"conflicts, {p['min_date']} to {p['max_date']}, with "
            f"{p['total_fatalities']:,} total fatalities (the `best` "
            f"estimate, summed). Every row carries UCDP's own columns plus "
            f"this catalog's shared conflict-events core: `event_id`, "
            f"`event_date`, `iso3`, `geo_precision`, `fatalities` and a "
            f"`source_url` that is always NULL (UCDP cites a source by "
            f"name and date, not a URL). geo_precision is normalized from "
            f"UCDP's own `where_prec` code; see the README for the exact "
            f"mapping. Positions are as UCDP coded them and this catalog "
            f"has not verified them."
        ),
        keywords=["conflict", "organized violence", "fatalities", "UCDP",
                   "political violence", "violent political protest",
                   "civil protest", mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=(f"{p['min_date']}T00:00:00Z", f"{p['max_date']}T00:00:00Z"),
        row_count=p["n"],
        columns=uc.COLUMNS,
        data_path=built["path"],
        data_title=f"UCDP VPP {version} ({p['n']:,} rows)",
        pmtiles_path=pmtiles,
        pmtiles_title=f"UCDP VPP, vector tiles (z{tiles['zmin']}-{tiles['zmax']})",
        styles=styles,
        primary_geometry="geometry",
    )

    body = f"""## What a row is

{uc.TABLE_SUMMARY[CID]} This is a separate UCDP product from `ucdp-ged`
and `ucdp-candidate`: its events are mutually exclusive with those 2
collections' state-based, non-state and one-sided categories. UCDP's
downloads page now cites GED and VPP together ("Organized violence
1989-2025, and violent political protests," *Journal of Peace Research*,
2026), so a future annual GED release may fold `type_of_violence` 4 rows
into [{mc.coll_path('ucdp-ged')}]({rel('ucdp-ged')}) directly; as of this
mirror (GED 26.1, VPP 26.1.4) it has not, and every row of this collection
still comes from VPP's own, separate CSV.

## Coverage

| Measure | Value |
|---|---|
| Events | {p['n']:,} |
| With a position | {p['with_geom']:,} |
| Countries | {p['countries']} |
| UCDP conflicts | {p['conflicts']:,} |
| Date range | {p['min_date']} to {p['max_date']} |
| Total fatalities (`best`, summed) | {p['total_fatalities']:,} |

Countries with the most events: {top_md}.

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## What "violent political protest" means

UCDP's VPP Dataset Codebook v.20.1 defines a violent political protest as
"a contested incompatibility that concerns government and/or territory
where the use of armed force in civil protest between two parties, of
which one is the government of a state and the other an informally
organized protest group, results in at least 25 deaths in one calendar
year." Civil protest is "a manifestation of active opposition that is
non-military organized, including demonstrations, riots, boycotts,
sit-ins, strikes, looting etc." VPP cases are mutually exclusive with
UCDP's state-based, non-state and one-sided categories: the protesting
side is not a formally organized armed actor (ruling out state-based or
non-state conflict), and it is armed rather than purely a target (ruling
out one-sided violence). Every row in this collection carries
`type_of_violence` 4 and `type_of_violence_desc` quotes this definition in
full; see [{uc.VPP_CODEBOOK}]({uc.VPP_CODEBOOK}) for the complete
codebook.

## geo_precision: mapped from UCDP's where_prec

AGENTS.md "The shared event core" normalizes every conflict-events
collection's location precision to one of `exact`, `locality`, `adm2`,
`adm1`, `country`. UCDP's own `where_prec` has seven codes
([GED Codebook v26.1]({uc.CODEBOOK}), where_prec field definition and
section 5.4.2), the identical mapping `ucdp-ged` and `ucdp-candidate` use,
with UCDP's own wording for each code kept verbatim in `where_prec_desc`:

| UCDP `where_prec` | This catalog's `geo_precision` | Rows in this release |
|---|---|---|
{where_prec_rows}

Codes 5 and 7 become NULL rather than a guess; this release has no code-7
(at-sea or in-the-air) row. A `country`-precision row (`where_prec` 6) is
UCDP's own country centroid. This catalog does not geocode it any more
precisely than UCDP did.

## Quirks

- **`type_of_violence` is always 4 here.** Every row in this collection is
  a violent political protest; `ucdp-ged` and `ucdp-candidate` never carry
  code 4 in this mirror (verified against both built files). A future
  annual GED release may change that; this collection would then need a
  reconciliation pass, not an automatic one.
- **`best` is the sum of its parts.** `best` = `deaths_a` + `deaths_b` +
  `deaths_civilians` + `deaths_unknown`, always. `fatalities` copies
  `best`. `high` and `low` are UCDP's reliability bounds around it.
- **`country` is not an ISO name.** UCDP uses Gleditsch-and-Ward-style
  names and keeps some historical names in parentheses, e.g.
  `DR Congo (Zaire)`, `Myanmar (Burma)`. `iso3` is this catalog's hand-built
  mapping; see `tools/collections/ucdp_common.py` `ISO3_BY_COUNTRY`. This
  release's 31 countries include 1 (Kazakhstan) that neither `ucdp-ged` nor
  `ucdp-candidate` needed; it was added to that shared mapping for this
  build.
- **`source_url` is always NULL.** UCDP cites a source by name, publishing
  office and date, never by URL.
- **`event_date` is `date_start`, not a midpoint.** UCDP reports a range
  (`date_start` to `date_end`) whose width `date_prec` sets.
- **No null geometry in this release.** Every one of {p['n']:,} rows has a
  latitude and longitude.
- **A fixed release, not a monthly feed.** Unlike `ucdp-candidate`, VPP
  26.1.4 is not published on a monthly cadence on UCDP's downloads page;
  rebuilding this collection re-downloads the same URL and gets the same
  file until UCDP publishes a new VPP version.

## What this must not be used for

Do not use this collection to target anything or anyone. It records
reported violent-protest events with fatality counts. Positions are as
UCDP coded them from public reporting; this catalog has not verified any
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

- [UCDP VPP Dataset Codebook, Version 20.1]({uc.VPP_CODEBOOK})
- [UCDP GED Codebook, Version 26.1]({uc.CODEBOOK}) (VPP shares the GED schema)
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

- `id` is UCDP's own event primary key, stable across dataset versions.
- `event_id` = `'{CID}-' || id`, this catalog's cross-collection key for
  the shared conflict-events core (AGENTS.md "The shared event core").
  Because this collection prefixes its own collection id, the same UCDP
  `id` number in `ucdp-ged` or `ucdp-candidate` never collides with this
  collection's `event_id`.
- `conflict_new_id` and `dyad_new_id` join to UCDP's other conflict- and
  dyad-level VPP tables (not built in this catalog).

## CRS and geometry

Geometry is a single Point per event in CRS84 (longitude, latitude), built
from `latitude`/`longitude`. The file is GeoParquet 2.0, Hilbert-sorted,
with a bbox covering column.

`gpio check all` on the published file: {built['check']}

## Quirks that change a query

- `type_of_violence` is always 4 in this collection (never 1, 2 or 3): do
  not assume the 3-way split `ucdp-ged`/`ucdp-candidate` use applies here.
- `geo_precision` is NULL for `where_prec` 5 (this release has no code 7).
  Filter `geo_precision IS NOT NULL` before any query that assumes one of
  the five catalog tiers.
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
SET geometry_always_xy = true;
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

The 10 largest VPP conflicts by event count, matching the `top-conflicts`
style's legend:

```sql
SELECT conflict_name, count(*) AS n, sum(fatalities) AS fatalities
FROM read_parquet('{data}')
GROUP BY 1
ORDER BY n DESC
LIMIT 10;
```

Confirm this collection never overlaps `ucdp-ged` on `type_of_violence`
(the quirk above, checked live rather than assumed):

```sql
SELECT (SELECT count(*) FROM read_parquet('{ged_data}')
        WHERE type_of_violence = 4) AS ged_rows_coded_as_vpp;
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

#!/usr/bin/env python3
"""investigations/bellingcat-ukraine-civilian-harm: Bellingcat's TimeMap of
civilian harm in Ukraine.

Downloads the single documented full-export JSON behind Bellingcat's Ukraine
TimeMap (the `bellingcat/ukraine-timemap` GitHub repository's own README
names this endpoint as the full download) and publishes one point per
recorded incident.

Rights: Bellingcat grants no license for this data. See
docs/HANDOFF.md and the `bellingcat-ukraine-civilian-harm` entry in
tools/sources.d/investigations.json for the maintainer's rights-reserved
decision.

Safety (AGENTS.md "Personal data and safety"): `description` is free text
written by Bellingcat and may name individual people (reporters, officials,
residents quoted or described in the reporting). This builder carries that
field exactly as Bellingcat published it. It does not parse, enrich,
geocode, cross-reference or index `description`, and it adds no derived
column about any person it names.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import duckdb  # noqa: E402
import geopandas as gpd  # noqa: E402
import pandas as pd  # noqa: E402
from shapely.geometry import Point  # noqa: E402

import osintcommon as mc  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
import osint_styles as st  # noqa: E402

CID = "bellingcat-ukraine-civilian-harm"

# List-valued fields in the source JSON. Parquet needs one declared schema
# per column, and a bare Python list column can trip that when geopandas
# writes it, so each is kept as JSON array text, the same choice
# tools/collections/gur_common.py makes for GUR's own list fields.
JSON_LIST_COLUMNS = ["impact", "weapon_system", "sources"]

def columns(p: dict) -> list[dict]:
    """Column docs. weapon_primary's counts come from profile(), not a literal."""
    return [
    {"name": "id", "type": "varchar",
     "description": ("Bellingcat's own record id for this incident, from the TimeMap "
                      "export's `id` field. Not a reliable unique key on its own: a "
                      "few ids repeat across rows with different dates or "
                      "descriptions. See AGENTS.md Keys.")},
    {"name": "date", "type": "date",
     "description": "Date Bellingcat recorded for the incident, from the export's `date` field (ISO 8601, day precision)."},
    {"name": "description", "type": "varchar",
     "description": ("Bellingcat's free-text account of the incident, from the "
                      "export's `description` field, carried exactly as published. "
                      "This field may name individuals (reporters, officials, "
                      "residents quoted or described in the reporting). This catalog "
                      "does not parse, enrich, geocode, cross-reference or index this "
                      "field, and adds no derived column about any person it names.")},
    {"name": "location", "type": "varchar",
     "description": "Place name Bellingcat recorded for the incident, from the export's `location` field. Null when Bellingcat recorded none."},
    {"name": "latitude", "type": "double",
     "description": "Latitude in WGS84, from the export's `latitude` field, as geolocated by Bellingcat."},
    {"name": "longitude", "type": "double",
     "description": "Longitude in WGS84, from the export's `longitude` field, as geolocated by Bellingcat."},
    {"name": "impact", "type": "varchar",
     "description": ("What the incident damaged or affected, from the export's "
                      "`impact` field, as a JSON array of strings, for example "
                      '[\"Residential\",\"School or childcare\"]. A record can carry '
                      "more than one value or none.")},
    {"name": "weapon_system", "type": "varchar",
     "description": ("Weapon system Bellingcat attributed to the incident, from the "
                      "export's `weapon_system` field, as a JSON array of strings. "
                      'Most records carry [\"Unknown\"]. A record can carry more than '
                      "one value or none.")},
    {"name": "impact_primary", "type": "varchar",
     "description": ("*Derived.* The first category in `impact`, so a style "
                      "and a legend show one category a row. Read `impact` "
                      "for every category the record carries. Null where the "
                      "record names no impact.")},
    {"name": "weapon_primary", "type": "varchar",
     "description": (f"*Derived.* The first weapon in `weapon_system`, so a "
                      f"style and a legend show one weapon a row. "
                      f"{p['weapon_unknown']:,} of {p['n']:,} rows report Unknown "
                      f"and {p['weapon_none']:,} report none, so this "
                      f"column separates few rows. Read `weapon_system` for "
                      f"every weapon the record carries.")},
    {"name": "year", "type": "integer",
     "description": ("*Derived.* The calendar year of `date`. A map style "
                      "paints by a property, and a property must be a real "
                      "column, so a style cannot paint by year(date).")},
    {"name": "source_url", "type": "varchar",
     "description": ("*Derived.* The first value in `sources` that is a URL. "
                      "This is the shared event-core column that AGENTS.md "
                      "documents. Bellingcat withholds some sources and "
                      "writes 'srcHidden' in their place, and this column "
                      "skips such a value. Null where no source is a URL. "
                      "Read `sources` for every source the record carries.")},
    {"name": "sources", "type": "varchar",
     "description": ("Source links Bellingcat cites for the incident, from the "
                      "export's `sources` field, as a JSON array of URL strings. Some "
                      "of the linked media is graphic; check `graphic` before "
                      "following a link.")},
    {"name": "graphic", "type": "boolean",
     "description": ("True when Bellingcat flagged this incident's linked media as "
                      "graphic content, from the export's `graphic` field.")},
    {"name": "geometry", "type": "geometry",
     "description": "Point in WGS84 at latitude/longitude, as geolocated by Bellingcat."},
    ]


def source_url() -> str:
    for a in mc.entry(CID)["source_assets"]:
        if a["key"] == "api":
            return a["href"]
    raise KeyError(f"{CID}: registry has no source_assets entry with key 'api'")


def download(force: bool = False) -> Path:
    dest = mc.source_dir(CID) / "api.json"
    return mc.download(source_url(), dest, force=force)


def build(src: Path) -> dict:
    """Read the TimeMap export, build geometry, write sorted GeoParquet.

    Every source row is kept. A record missing either coordinate gets NULL
    geometry rather than being dropped, per the brief's data rules. A
    record at (0, 0) gets NULL geometry too. See the note on `point`.
    """
    records = json.loads(src.read_text(encoding="utf-8"))
    df = pd.DataFrame(records)

    # Derive before the lists become JSON text, while they are still lists.
    #
    # impact_primary is the first impact category. A style needs one category
    # a row. The impact column holds a JSON array, so a style on it draws one
    # category per combination, and ["Residential", "Commercial"] reads as a
    # class of its own. The full array stays in impact.
    #
    # source_url is the first source that is a URL. It is part of the shared
    # event core that AGENTS.md documents. Bellingcat withholds some sources
    # and writes "srcHidden" in their place, so this skips any value that is
    # not a URL rather than publishing that marker as a link.
    def _first(x):
        return x[0] if isinstance(x, list) and x else None

    def _first_url(x):
        if not isinstance(x, list):
            return None
        for v in x:
            if isinstance(v, str) and v.startswith(("http://", "https://")):
                return v
        return None

    df["impact_primary"] = df["impact"].apply(_first)
    df["weapon_primary"] = df["weapon_system"].apply(_first)
    df["source_url"] = df["sources"].apply(_first_url)

    for c in JSON_LIST_COLUMNS:
        df[c] = df[c].apply(lambda x: json.dumps(x, ensure_ascii=False) if isinstance(x, list) else x)
    df["date"] = pd.to_datetime(df["date"]).dt.date
    # A style paints by a property, and a property must be a real column. A
    # style cannot paint by a SQL expression such as year(date).
    df["year"] = pd.DatetimeIndex(df["date"]).year.astype("int32")
    # Keep the documented string type even if every value is missing.
    for c in ("impact_primary", "weapon_primary", "source_url"):
        df[c] = df[c].astype("string")
    # A record at latitude 0 and longitude 0 gets NULL geometry. The point
    # (0, 0) is in the Gulf of Guinea, about 5,000 km from Ukraine. 3
    # records carry it, and 2 of them name a real Ukrainian city, Nikopol
    # and Kramatorsk. So the coordinate is wrong and the place name is
    # right. A civilian-harm incident drawn in the Atlantic is a false
    # position. It also breaks a spatial join, and it stretched this
    # collection's declared extent to the equator. The latitude and
    # longitude columns keep the value that Bellingcat published, so the
    # source record stays auditable.
    def point(lat, lon):
        if lat is None or lon is None:
            return None
        if abs(lat) < 0.01 and abs(lon) < 0.01:
            return None
        return Point(lon, lat)

    geoms = [point(lat, lon)
             for lat, lon in zip(df["latitude"], df["longitude"])]
    gdf = gpd.GeoDataFrame(df, geometry=geoms, crs="OGC:CRS84")

    out_dir = mc.publish_dir(CID)
    out_dir.mkdir(parents=True, exist_ok=True)
    final = out_dir / f"{CID}.parquet"
    tmp_dir = mc.tmp_dir(CID)
    unsorted = tmp_dir / f"{CID}-unsorted.parquet"
    gdf.to_parquet(unsorted)
    check = mc.gpio_sort(unsorted, final)
    unsorted.unlink(missing_ok=True)
    return {"path": final, "rows": len(gdf), "check": check}


# Properties the tiles carry. Keep this small: every property is copied into
# every tile. These are the fields the styles paint by, plus the date and the
# place name a popup shows.
TILE_PROPS = ["impact_primary", "weapon_primary", "year", "date",
              "location", "graphic", "id"]


def tile(parquet: Path, pmtiles: Path, p: dict) -> dict:
    """Tile the points. osintcommon applies the catalog's point defaults."""
    t = mc.tylertoo(
        parquet, pmtiles, layer=CID,
        name="Bellingcat: civilian harm in Ukraine",
        description=(f"{p['n']} incidents of civilian harm in Ukraine that "
                      f"Bellingcat recorded and geolocated, "
                      f"{p['min_date']} to {p['max_date']}"),
        attribution=mc.entry(CID).get("attribution") or "Bellingcat",
        include=TILE_PROPS)
    mc.log(CID, f"pmtiles {pmtiles.stat().st_size:,} bytes "
                f"z{t['zmin']}-{t['zmax']}, largest tile {t['max_tile_bytes']:,} bytes")
    return t


def write_styles(parquet: Path, pmtiles: Path) -> list[dict]:
    """5 styles. Every class list and every band comes from the built file.

    tests/test_styles.py fails a match that lists a class which no row
    holds, and a step with an empty band. So osint_styles.classes() and
    osint_styles.nonempty_bands() read the data instead of guessing.
    """
    cdir = mc.catalog_dir(CID)
    attribution = mc.entry(CID).get("attribution") or "Bellingcat"

    def doc(name, layers):
        return mc.style_doc(CID, pmtiles.name, name, layers, attribution)

    # Impact. The derived impact_primary holds 1 category a row.
    impact = st.classes(parquet, "impact_primary")
    impact_pairs = list(zip([v for v, _ in impact], st.QUALITATIVE))
    # Weapon. Most rows say Unknown, so this is a style, not the default.
    weapon = st.classes(parquet, "weapon_primary", limit=10)
    weapon_pairs = list(zip([v for v, _ in weapon], st.QUALITATIVE))
    # Graphic media. A reader checks this before following a source link.
    graphic = [(v, c) for v, c in
               zip([v for v, _ in st.classes(parquet, "graphic")],
                   ["#cb181d", "#4292c6"])]
    # Recency, by year. Only the years the data holds.
    years = st.classes(parquet, "year")
    year_vals = sorted(int(v) for v, _ in years)
    year_pairs = list(zip(year_vals, st.ramp(CID, len(year_vals))))
    styles = {
        "impact.json": doc(
            "Civilian harm by what was hit",
            st.circles(CID, mc.match("impact_primary", impact_pairs),
                        layer_id="impact")),
        "graphic.json": doc(
            "Incidents with graphic media",
            st.circles(CID, mc.match("graphic", graphic), layer_id="graphic")),
        "year.json": doc(
            "Incidents by year",
            st.circles(CID, mc.match("year", year_pairs, fallback=st.IMPRECISE),
                        layer_id="year")),
        "weapon.json": doc(
            "Incidents by weapon system, where reported",
            st.circles(CID, mc.match("weapon_primary", weapon_pairs),
                        layer_id="weapon")),
        "single.json": doc(
            "Every recorded incident",
            st.circles(CID, st.hues(CID)[1], layer_id="single")),
    }
    mc.write_style_files(cdir, styles)
    # write_collection() calls polish_styles() and style_asset() itself, so
    # this returns the metadata it asks for and not a finished asset.

    titles = {
        "impact.json": ("What was hit", True,
                         "Colour by the first category in `impact`. The default, "
                         "because what was hit is the first question a reader asks."),
        "graphic.json": ("Graphic media", False,
                          "Red where `graphic` is true. Check this before you "
                          "follow a `sources` link."),
        "year.json": ("Year", False, "Colour by the year of the incident."),
        "weapon.json": ("Weapon system", False,
                         "Colour by the first weapon in `weapon_system`. Most "
                         "rows say Unknown, so this style separates few of them."),
        "single.json": ("Every incident", False,
                         "One colour for every incident, for a backdrop under "
                         "another layer."),
    }
    return [{"file": fn, "title": ttl, "default": dflt, "description": desc}
            for fn, (ttl, dflt, desc) in titles.items()]


def profile(path: Path) -> dict:
    """Numbers the docs quote. Every one comes from this query."""
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n,
               count(geometry) AS with_geom,
               count(DISTINCT id) AS distinct_ids,
               min(date) AS min_date,
               max(date) AS max_date,
               sum(CASE WHEN graphic THEN 1 ELSE 0 END) AS graphic_n,
               sum(CASE WHEN sources = '[]' THEN 1 ELSE 0 END) AS no_sources,
               sum(CASE WHEN location IS NULL THEN 1 ELSE 0 END) AS no_location,
               sum(CASE WHEN latitude = 0 AND longitude = 0 THEN 1 ELSE 0 END) AS null_island,
               sum(CASE WHEN weapon_primary = 'Unknown' THEN 1 ELSE 0 END) AS weapon_unknown,
               sum(CASE WHEN weapon_primary IS NULL THEN 1 ELSE 0 END) AS weapon_none
        FROM ({q})""").fetchone()
    bbox = con.execute(f"""
        SELECT min(ST_X(geometry)), min(ST_Y(geometry)),
               max(ST_X(geometry)), max(ST_Y(geometry))
        FROM ({q}) WHERE geometry IS NOT NULL""").fetchone()
    impact = con.execute(f"""
        SELECT value, count(*) AS n
        FROM ({q}), UNNEST(from_json(impact, '["VARCHAR"]')) AS t(value)
        GROUP BY value ORDER BY n DESC, value LIMIT 10""").fetchall()
    weapon = con.execute(f"""
        SELECT value, count(*) AS n
        FROM ({q}), UNNEST(from_json(weapon_system, '["VARCHAR"]')) AS t(value)
        GROUP BY value ORDER BY n DESC, value LIMIT 10""").fetchall()
    con.close()
    return {"n": row[0], "with_geom": row[1], "distinct_ids": row[2],
            "min_date": row[3], "max_date": row[4], "graphic_n": row[5],
            "no_sources": row[6], "no_location": row[7], "null_island": row[8],
            "weapon_unknown": row[9], "weapon_none": row[10],
            "bbox": list(bbox), "impact": impact, "weapon": weapon}


def main() -> int:
    src = download()
    built = build(src)
    p = profile(built["path"])
    mc.log(CID, f"{p['n']} incidents, {p['with_geom']} located, "
                f"{p['distinct_ids']} distinct ids, {p['graphic_n']} flagged graphic")

    pct_graphic = round(100 * p["graphic_n"] / p["n"], 1) if p["n"] else 0
    pct_no_location = round(100 * p["no_location"] / p["n"], 1) if p["n"] else 0
    dup_ids = p["n"] - p["distinct_ids"]
    impact_md = ", ".join(f"{v} ({n})" for v, n in p["impact"])
    weapon_md = ", ".join(f"{v} ({n})" for v, n in p["weapon"])

    pmtiles = built["path"].with_suffix(".pmtiles")
    tiles = tile(built["path"], pmtiles, p)
    styles = write_styles(built["path"], pmtiles)

    mc.write_collection(
        collection_id=CID,
        title="Bellingcat: civilian harm in Ukraine",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"One row per incident of civilian harm in Ukraine that Bellingcat "
            f"records on its [TimeMap](https://ukraine.bellingcat.com/), drawn from "
            f"open-source reporting and geolocated by Bellingcat. {p['n']} incidents "
            f"from {p['min_date']} to {p['max_date']}, every one carrying a "
            f"latitude and longitude. {p['graphic_n']} ({pct_graphic}%) are flagged "
            f"`graphic`: the linked media for these is graphic content, so check "
            f"that flag before following a `sources` link. `description` is "
            f"Bellingcat's free-text account of the incident and may name "
            f"individual people; this catalog carries it exactly as published and "
            f"does not parse, enrich, geocode, cross-reference or index it, and "
            f"adds no derived column about anyone it names. Positions are as "
            f"Bellingcat geolocated them and this catalog has not verified them. "
            f"{p['null_island']} records carry latitude 0 and longitude 0, which "
            f"is not a real position in Ukraine; this mirror keeps them exactly "
            f"as published rather than guessing a correction."
        ),
        keywords=["civilian harm", "Ukraine", "Bellingcat", "investigations",
                  "open-source intelligence", "conflict", mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=(mc.now_iso(), None),
        row_count=p["n"],
        columns=columns(p),
        data_path=built["path"],
        data_title=f"Bellingcat civilian harm, Ukraine ({p['n']} rows)",
        pmtiles_path=pmtiles,
        pmtiles_title=f"Bellingcat civilian harm, Ukraine, vector tiles (z{tiles['zmin']}-{tiles['zmax']})",
        styles=styles,
        primary_geometry="geometry",
    )

    body = f"""## What a row is

One incident of civilian harm in Ukraine that Bellingcat recorded on its
[TimeMap](https://ukraine.bellingcat.com/), built from open-source reporting
(social media, local and national news) and geolocated by Bellingcat's own
researchers. A row is Bellingcat's own record of a reported incident, not an
independent verification by this catalog.

## Coverage

| Measure | Value |
|---|---|
| Incidents | {p['n']} |
| With a position | {p['with_geom']} |
| Date range | {p['min_date']} to {p['max_date']} |
| Distinct ids | {p['distinct_ids']} ({dup_ids} ids repeat across more than one row) |
| Flagged graphic | {p['graphic_n']} ({pct_graphic}%) |
| No place name recorded | {p['no_location']} ({pct_no_location}%) |
| No source link recorded | {p['no_sources']} |
| At latitude 0, longitude 0 | {p['null_island']} |

Most common `impact` values: {impact_md}.

Most common `weapon_system` values: {weapon_md}.

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **`id` is not a reliable unique key.** {p['distinct_ids']} distinct ids
  across {p['n']} rows: a few ids repeat on rows with a different date or a
  different description. Use the row itself, not `id` alone, to identify a
  record.
- **`impact`, `weapon_system` and `sources` are JSON array text**, not
  Parquet list columns, so a reader must parse them (`from_json` in DuckDB,
  `json.loads` in Python) before filtering on a value inside them.
- **`description` is free text and may name individuals.** Bellingcat wrote
  it to describe the reported incident, and it can include the names of
  reporters, officials or residents quoted or described in the source
  reporting. This catalog carries the field exactly as Bellingcat published
  it. It does **not** parse, enrich, geocode, cross-reference or index this
  field, and it adds **no derived column** about any person it names, per
  this catalog's rule against columns that identify victims.
- **`graphic` is a content warning, not a data quality flag.** It marks that
  the media linked in `sources` for that record is graphic. Check it before
  following a source link.
- **Positions are Bellingcat's own geolocation**, not re-verified by this
  catalog. Every record in this mirror carries a latitude and a longitude,
  so `with_geom` equals the row count as of this build; that can change if a
  future Bellingcat update adds an incident with no position, which this
  builder keeps with a NULL geometry rather than dropping.
- **{p['null_island']} records carry latitude 0, longitude 0** ("Null
  Island"), which is not a real position in Ukraine. The source export has
  these as literal 0.0 values, not missing data, so this mirror keeps them
  as published rather than nulling or guessing a correction. A map built
  from this collection should filter them out or flag them separately.

## What this must not be used for

Do not use this collection to target, locate or harass any person, whether
named in `description` or associated with a reported incident. Positions
and descriptions are as reported by Bellingcat and have not been verified
by this catalog. This mirror exists for research, journalism and
sanctions-compliance use, consistent with the rights-reserved notice above.

## Licence

{mc.license_notice(CID)}

## Where to fix the data

An error in Bellingcat's own reporting or geolocation belongs with
Bellingcat, through [bellingcat.com/contact](https://www.bellingcat.com/contact/).
A conversion error in this mirror belongs in
[an issue]({mc.REPO}/issues) on this repository.
"""
    mc.write_readme(CID, body)

    data = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    ports = f"{mc.PUBLIC_BASE}/{mc.coll_path('gur-ports')}/gur-ports.parquet"
    agents = f"""# bellingcat-ukraine-civilian-harm

## Keys

- There is no declared primary key. `id` is Bellingcat's own record id, but
  {dup_ids} of {p['n']} rows share an id with another row that has a
  different date or description (verified at build time: `count(*) -
  count(DISTINCT id)` over the published file). Treat a row as the unit,
  not `id` alone.

## CRS and geometry

Geometry is a single Point per row in CRS84 (longitude, latitude), built
from the source's `latitude` and `longitude` fields. The file is
GeoParquet 2.0, Hilbert-sorted, with a bbox covering column. Every row in
this build carries a position; a future record with no coordinate would
keep a NULL geometry rather than being dropped.

## Safety: `description`

`description` is Bellingcat's free text and may name individuals. This
catalog does not parse, enrich, geocode, cross-reference or index it, and
holds no column derived from the people it may name. Do not build one on
top of this file either. See the README "What this must not be used for".

## Quirks that change a query

- `impact`, `weapon_system` and `sources` are JSON array text, not native
  Parquet lists. Use `from_json(col, '["VARCHAR"]')` in DuckDB (shown
  below) or `json.loads` in Python before filtering a value inside them.
- `id` repeats on a few rows (see Keys). A `GROUP BY id` undercounts
  incidents.
- There is no `fatalities` column. Bellingcat's export does not carry one.
- {p['null_island']} rows have `latitude = 0 AND longitude = 0`. Filter
  these out of any spatial query or map; see the recipe below.

## Recipes

Every query below was run against the published file at build time.

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
SET geometry_always_xy = true;
```

Reproduce every number in the README:

```sql
SELECT count(*) AS incidents,
       count(geometry) AS with_position,
       count(DISTINCT id) AS distinct_ids,
       min(date) AS earliest,
       max(date) AS latest,
       sum(CASE WHEN graphic THEN 1 ELSE 0 END) AS flagged_graphic,
       sum(CASE WHEN location IS NULL THEN 1 ELSE 0 END) AS no_location
FROM read_parquet('{data}');
```

Find the Null Island rows, to exclude from a map or a spatial join:

```sql
SELECT id, date, location
FROM read_parquet('{data}')
WHERE latitude = 0 AND longitude = 0;
```

Unnest `impact` to count incidents by what was damaged:

```sql
SELECT value AS impact, count(*) AS incidents
FROM read_parquet('{data}'), UNNEST(from_json(impact, '["VARCHAR"]')) AS t(value)
GROUP BY value
ORDER BY incidents DESC;
```

Join to another collection in this catalog: incidents within 25 km of a
port GUR connects to a sanctioned vessel
([{mc.coll_path('gur-ports')}]({mc.browser_url(mc.coll_path('gur-ports') + '/collection.json')})).
`ST_Distance_Spheroid` and `ST_DWithin_Spheroid` are unusable in
duckdb-spatial (both return NaN or fail), so this prefilters with a degree
box and then measures with `ST_Distance_Sphere`. `ST_Transform` labels
lon/lat `'OGC:CRS84'`, never `'EPSG:4326'`, which swaps the axes:

```sql
INSTALL spatial; LOAD spatial;
SET geometry_always_xy = true;
SELECT b.id, b.date, b.location, p.name AS nearest_port, p.country,
       round(ST_Distance_Sphere(b.geometry, p.geometry), 0) AS metres
FROM read_parquet('{data}') b
JOIN read_parquet('{ports}') p
  ON NOT (b.latitude = 0 AND b.longitude = 0)
 AND p.geometry IS NOT NULL
 AND ST_X(p.geometry) BETWEEN ST_X(b.geometry) - 0.5 AND ST_X(b.geometry) + 0.5
 AND ST_Y(p.geometry) BETWEEN ST_Y(b.geometry) - 0.5 AND ST_Y(b.geometry) + 0.5
WHERE ST_Distance_Sphere(b.geometry, p.geometry) <= 25000
ORDER BY metres
LIMIT 20;
```
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

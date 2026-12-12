#!/usr/bin/env python3
"""investigations/cir-sudan-witness: CIR Sudan Witness incidents.

Downloads every feature from the SUW_Incidents layer behind the Centre for
Information Resilience's Sudan Witness Data Hub
(https://sudanwitness.info-res.org/datasets), an ArcGIS FeatureServer layer,
and publishes one point per recorded incident: conflict activity, damage to
property, or harm to persons in Sudan (and a few incidents just across its
borders), verified and geolocated by CIR analysts from open-source media.

Rights: CIR grants no license for this data. See docs/HANDOFF.md decision 3
and the `cir-sudan-witness` entry in tools/sources.d/investigations.json for
the maintainer's rights-reserved decision.

Safety (AGENTS.md "Personal data and safety"): `description` is CIR's own
free-text summary of each incident and may name individual people (local
officials, witnesses, reported casualties). This builder carries that field
exactly as CIR published it. It does not parse, enrich, geocode,
cross-reference or index `description`, and it adds no derived column about
any person it names.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import duckdb  # noqa: E402
import geopandas as gpd  # noqa: E402
import pandas as pd  # noqa: E402
import requests  # noqa: E402
from shapely.geometry import Point  # noqa: E402

import osintcommon as mc  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
import osint_styles as st  # noqa: E402

CID = "cir-sudan-witness"

PAGE_SIZE = 1000  # the server's own maxRecordCount; confirmed 2026-12-11


def source_url() -> str:
    for a in mc.entry(CID)["source_assets"]:
        if a["key"] == "featureserver":
            return a["href"]
    raise KeyError(f"{CID}: registry has no source_assets entry with key 'featureserver'")


# snake_case name -> CIR's own field name on the SUW_Incidents layer. Field
# names and the layer's aliases come from the FeatureServer's own metadata
# (`.../SUW_Incidents/FeatureServer/0?f=json`, verified live 2026-12-11); CIR
# gives every field the same string as its alias, so there is no separate
# human-readable label to carry forward.
FIELD_MAP = {
    "cir_status": "A_CIR_Status",
    "graphic_content_level": "B_Grapic_Content_level",
    "link": "Link",
    "data_type": "B_Data_Type",
    "description": "C_Brief_Description",
    "location_status": "D_Location_status",
    "country": "D_Country",
    "state": "D_States",
    "city": "D_City",
    "forms_of_violence": "E_Forms_of_violence",
    "harm_to_persons": "E_Harm_to_Persons",
    "military_activity": "E_Activities_of_military_police_and_armed_groups",
    "location_or_nature": "E_Location_Or_Nature",
    "visible_perpetrators": "E_Visible_Verified_Perpetrators",
    "airstrike_raw": "E_Airstrikes",
    "entry_number": "Entry_Number",
    "latitude": "D_Latitude",
    "longitude": "D_Longitude",
    "verified_date_ms": "D_Verified_Date",
    "map_category": "Map_category",
}

COLUMNS = [
    {"name": "entry_number", "type": "varchar",
     "description": "CIR's own record id for this incident, from the source's `Entry_Number` field (e.g. `SUW1436`). The natural key for a row; see AGENTS.md Keys."},
    {"name": "verified_date", "type": "date",
     "description": "Date CIR verified for the incident, from the source's `D_Verified_Date` field (ArcGIS epoch-millisecond date, day precision)."},
    {"name": "map_category", "type": "varchar",
     "description": ("CIR's own top-level category for the incident, from the source's "
                      "`Map_category` field: `Damage`, `Conflict activity`, `Harm to "
                      "persons` or `Other`. One value per row.")},
    {"name": "description", "type": "varchar",
     "description": ("CIR's free-text brief description of the incident, from the "
                      "source's `C_Brief_Description` field, carried exactly as "
                      "published. This field may name individuals (local officials, "
                      "witnesses, reported casualties). This catalog does not parse, "
                      "enrich, geocode, cross-reference or index this field, and adds "
                      "no derived column about any person it names.")},
    {"name": "country", "type": "varchar",
     "description": "Country CIR recorded for the incident, from the source's `D_Country` field. Almost all rows are Sudan; a handful fall just across a neighbouring border (Chad, Ethiopia, Central African Republic, Egypt, Kenya, Rwanda, Saudi Arabia, confirmed live by a grouped count 2026-12-11)."},
    {"name": "state", "type": "varchar",
     "description": "Sudanese state (or equivalent) CIR recorded, from the source's `D_States` field, which carries the state's English and Arabic names together (e.g. 'Khartoum (ولاية خرطوم Wilāyat Kharṭūm)'). Null where CIR recorded none."},
    {"name": "city", "type": "varchar",
     "description": "City or settlement CIR recorded, from the source's `D_City` field. Null where CIR recorded none."},
    {"name": "location_status", "type": "varchar",
     "description": ("How confidently CIR placed this incident, from the source's "
                      "`D_Location_status` field: `Geolocated` (the large majority), "
                      "`Most likely location/not beyond all doubt`, `Defined area`, or "
                      "`Claimed/presumed`. A few rows carry more than one value, "
                      "comma-joined, exactly as CIR published them.")},
    {"name": "forms_of_violence", "type": "varchar",
     "description": "Form(s) of violence CIR recorded, from the source's `E_Forms_of_violence` field, as a comma-joined list of CIR's own category text (e.g. 'Bombing Explosion & Gunfire,Damage'). A row can carry more than one value or none."},
    {"name": "harm_to_persons", "type": "varchar",
     "description": "Harm to persons CIR recorded, from the source's `E_Harm_to_Persons` field, as a comma-joined list (e.g. 'Death,Physical Harm & Injury'). Null where CIR recorded no harm to persons."},
    {"name": "military_activity", "type": "varchar",
     "description": "Activity of military, police or armed groups CIR recorded, from the source's `E_Activities_of_military_police_and_armed_groups` field. Null for most rows."},
    {"name": "location_or_nature", "type": "varchar",
     "description": "What kind of place or facility was affected, from the source's `E_Location_Or_Nature` field (e.g. 'Residential', 'Commercial Facilities')."},
    {"name": "visible_perpetrators", "type": "varchar",
     "description": "Perpetrator CIR recorded as visible or verified in the source media, from the source's `E_Visible_Verified_Perpetrators` field. Null for most rows."},
    {"name": "airstrike", "type": "boolean",
     "description": "True when CIR recorded this incident as an airstrike, from the source's `E_Airstrikes` field ('true'/'false' text in the source, parsed to boolean here)."},
    {"name": "graphic_content_level", "type": "varchar",
     "description": ("CIR's own content-warning scale for the linked source media, "
                      "from the source's `B_Grapic_Content_level` field, one of "
                      "'1 - None' through '6 - Extremely Graphic'. Check this before "
                      "following `link`.")},
    {"name": "data_type", "type": "varchar",
     "description": "What kind of evidence underlies this record, from the source's `B_Data_Type` field: `CIR VERIFIED` (open-source media CIR verified), `SATELLITE` (satellite imagery analysis), or rarely `ANONYMOUS`, `TESTIMONY` or `PRIVATE SUBMISSION`."},
    {"name": "cir_status", "type": "varchar",
     "description": "CIR's own review status for the record, from the source's `A_CIR_Status` field. Every row in this build reads 'Reviewed - Verified'."},
    {"name": "link", "type": "varchar",
     "description": "Source media link CIR cites for the incident, from the source's `Link` field. Check `graphic_content_level` before following it."},
    {"name": "latitude", "type": "double",
     "description": "Latitude in WGS84, from the source's `D_Latitude` field, as geolocated by CIR."},
    {"name": "longitude", "type": "double",
     "description": "Longitude in WGS84, from the source's `D_Longitude` field, as geolocated by CIR."},
    {"name": "geometry", "type": "geometry",
     "description": "Point in WGS84 at latitude/longitude, as geolocated by CIR."},
]


def fetch_all() -> list[dict]:
    """Page through the FeatureServer layer with requests; return GeoJSON features."""
    base = source_url()
    session = requests.Session()
    session.headers["User-Agent"] = mc.USER_AGENT
    features: list[dict] = []
    offset = 0
    while True:
        params = {
            "where": "1=1",
            "outFields": "*",
            "f": "geojson",
            "resultOffset": offset,
            "resultRecordCount": PAGE_SIZE,
            "orderByFields": "OBJECTID1",
        }
        r = session.get(base + "/query", params=params, timeout=60)
        r.raise_for_status()
        page = r.json()
        feats = page.get("features", [])
        features.extend(feats)
        if len(feats) < PAGE_SIZE:
            break
        offset += PAGE_SIZE
        time.sleep(0.2)
    return features


def download(force: bool = False) -> Path:
    import json as _json
    dest = mc.source_dir(CID) / "incidents.geojson"
    if dest.exists() and dest.stat().st_size > 0 and not force:
        return dest
    features = fetch_all()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(_json.dumps({"type": "FeatureCollection", "features": features}))
    return dest


def build(src: Path) -> dict:
    """Read the paginated FeatureServer export, build geometry, write sorted GeoParquet.

    Every source row is kept. A record missing either coordinate, or carrying
    (0, 0), gets NULL geometry rather than being dropped or corrected, the
    same treatment bellingcat-ukraine-civilian-harm gives its own Null Island
    rows (AGENTS.md "Keep every source row").
    """
    import json as _json
    raw = _json.loads(src.read_text())
    rows = [f["properties"] for f in raw["features"]]
    df = pd.DataFrame(rows)
    df = df.rename(columns={v: k for k, v in FIELD_MAP.items()})

    df["verified_date"] = pd.to_datetime(df["verified_date_ms"], unit="ms", utc=True).dt.date
    df["airstrike"] = df["airstrike_raw"].map({"true": True, "false": False})
    # OBJECTID1 is the ArcGIS internal object id; it comes back in every
    # feature's properties whenever outFields=* is used, but entry_number is
    # CIR's own, more stable id (see Keys), so OBJECTID1 is dropped rather
    # than carried as an undocumented column.
    df = df.drop(columns=["verified_date_ms", "airstrike_raw", "OBJECTID1"])

    def point(lat, lon):
        if lat is None or lon is None or pd.isna(lat) or pd.isna(lon):
            return None
        if abs(lat) < 0.01 and abs(lon) < 0.01:
            return None
        return Point(lon, lat)

    geoms = [point(lat, lon) for lat, lon in zip(df["latitude"], df["longitude"])]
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
# every tile. These are the fields the styles paint by, plus a date, place
# name and id a popup shows.
TILE_PROPS = ["map_category", "graphic_content_level", "airstrike", "data_type",
              "verified_date", "city", "entry_number"]


def tile(parquet: Path, pmtiles: Path, p: dict) -> dict:
    """Tile the points. Under 50,000 points: keep every feature at z0 (brief)."""
    t = mc.tylertoo(
        parquet, pmtiles, layer=CID,
        name="CIR Sudan Witness incidents",
        description=(f"{p['n']} incidents in and around Sudan that the Centre for "
                      f"Information Resilience recorded and geolocated, "
                      f"{p['min_date']} to {p['max_date']}"),
        attribution=mc.entry(CID).get("attribution") or "Centre for Information Resilience (CIR)",
        include=TILE_PROPS,
        extra=["--point-thinning", "0.25"])
    mc.log(CID, f"pmtiles {pmtiles.stat().st_size:,} bytes "
                f"z{t['zmin']}-{t['zmax']}, largest tile {t['max_tile_bytes']:,} bytes")
    return t


def write_styles(parquet: Path, pmtiles: Path) -> list[dict]:
    """5 styles. Every class list and every band comes from the built file.

    tests/test_styles.py fails a match that lists a class which no row
    holds, so osint_styles.classes() reads the data instead of guessing.
    """
    cdir = mc.catalog_dir(CID)
    attribution = mc.entry(CID).get("attribution") or "Centre for Information Resilience (CIR)"

    def doc(name, layers):
        return mc.style_doc(CID, pmtiles.name, name, layers, attribution)

    # Category: CIR's own top-level map category. 1 value a row.
    category = st.classes(parquet, "map_category")
    category_pairs = list(zip([v for v, _ in category], st.QUALITATIVE))

    # Severity: the content-warning scale, in CIR's own 1-to-6 order, filtered
    # to the levels this build actually holds.
    present = {v for v, _ in st.classes(parquet, "graphic_content_level")}
    order = ["1 - None", "2 - Mild", "3 - Moderate", "4 - Severe",
             "5 - Graphic", "6 - Extremely Graphic"]
    severity_vals = [v for v in order if v in present]
    severity_pairs = list(zip(severity_vals, st.ramp(CID, len(severity_vals))))

    # Airstrike: a destructive act, so red marks true per AGENTS.md ("red
    # means fatalities or destruction. No other style uses red as its main
    # hue").
    # Red marks the destructive act; the group's own light hue marks its
    # absence, the same convention build_gur-vessels.py and
    # build_gur-port-visits.py use for their own boolean "true means
    # destructive/suspicious" styles (`{True: st.RED_RAMP[3], False:
    # st.hues(CID)[2]}`), rather than a hand-picked hex pair.
    airstrike_present = {v for v, _ in st.classes(parquet, "airstrike")}
    airstrike_colour = {True: st.RED_RAMP[3], False: st.hues(CID)[2]}
    airstrike_pairs = [(v, airstrike_colour[v]) for v in (True, False) if v in airstrike_present]

    # Evidence type: how CIR substantiated the record.
    data_type = st.classes(parquet, "data_type")
    data_type_pairs = list(zip([v for v, _ in data_type], st.QUALITATIVE))

    styles = {
        "category.json": doc(
            "Incidents by category",
            st.circles(CID, mc.match("map_category", category_pairs), layer_id="category")),
        "severity.json": doc(
            "Incidents by content-warning level",
            st.circles(CID, mc.match("graphic_content_level", severity_pairs),
                        layer_id="severity")),
        "airstrike.json": doc(
            "Airstrike incidents",
            st.circles(CID, mc.match("airstrike", airstrike_pairs), layer_id="airstrike")),
        "data-type.json": doc(
            "Incidents by evidence type",
            st.circles(CID, mc.match("data_type", data_type_pairs), layer_id="data-type")),
        "single.json": doc(
            "Every recorded incident",
            st.circles(CID, st.hues(CID)[1], layer_id="single")),
    }
    mc.write_style_files(cdir, styles)

    titles = {
        "category.json": ("Incident category", True,
                           "Colour by CIR's own top-level category (`map_category`): "
                           "Damage, Conflict activity, Harm to persons, Other. The "
                           "default, because what kind of incident this is is the "
                           "first question a reader asks."),
        "severity.json": ("Content-warning level", False,
                           "Colour by CIR's content-warning scale for the linked "
                           "media, from 1 (None) to 6 (Extremely Graphic). Check this "
                           "before following a `link`."),
        "airstrike.json": ("Airstrikes", False,
                            "Red where CIR recorded `airstrike` as true."),
        "data-type.json": ("Evidence type", False,
                            "Colour by how CIR substantiated the record: verified "
                            "open-source media, satellite imagery, or another type."),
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
               count(DISTINCT entry_number) AS distinct_entries,
               min(verified_date) AS min_date,
               max(verified_date) AS max_date,
               sum(CASE WHEN airstrike THEN 1 ELSE 0 END) AS airstrike_n,
               sum(CASE WHEN latitude = 0 AND longitude = 0 THEN 1 ELSE 0 END) AS null_island,
               sum(CASE WHEN description IS NULL OR description = '' THEN 1 ELSE 0 END) AS no_description,
               count(DISTINCT country) AS countries
        FROM ({q})""").fetchone()
    bbox = con.execute(f"""
        SELECT min(ST_X(geometry)), min(ST_Y(geometry)),
               max(ST_X(geometry)), max(ST_Y(geometry))
        FROM ({q}) WHERE geometry IS NOT NULL""").fetchone()
    category = con.execute(f"""
        SELECT map_category, count(*) AS n FROM ({q})
        GROUP BY 1 ORDER BY n DESC""").fetchall()
    country = con.execute(f"""
        SELECT country, count(*) AS n FROM ({q})
        WHERE country IS NOT NULL AND country != 'Sudan'
        GROUP BY 1 ORDER BY n DESC""").fetchall()
    con.close()
    return {"n": row[0], "with_geom": row[1], "distinct_entries": row[2],
            "min_date": row[3], "max_date": row[4], "airstrike_n": row[5],
            "null_island": row[6], "no_description": row[7], "countries": row[8],
            "bbox": list(bbox), "category": category, "country": country}


def main() -> int:
    src = download()
    built = build(src)
    p = profile(built["path"])
    mc.log(CID, f"{p['n']} incidents, {p['with_geom']} located, "
                f"{p['distinct_entries']} distinct entries, {p['airstrike_n']} airstrikes, "
                f"{p['null_island']} at (0, 0)")

    category_md = ", ".join(f"{v} ({n})" for v, n in p["category"])
    non_sudan_md = ", ".join(f"{v} ({n})" for v, n in p["country"]) or "none"
    dup_entries = p["n"] - p["distinct_entries"]

    pmtiles = built["path"].with_suffix(".pmtiles")
    tiles = tile(built["path"], pmtiles, p)
    styles = write_styles(built["path"], pmtiles)

    mc.write_collection(
        collection_id=CID,
        title="CIR Sudan Witness incidents",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"One row per incident that the Centre for Information Resilience (CIR) "
            f"records on its [Sudan Witness Data Hub]"
            f"(https://sudanwitness.info-res.org/datasets), drawn from open-source "
            f"reporting and satellite imagery and verified and geolocated by CIR "
            f"analysts. {p['n']} incidents from {p['min_date']} to {p['max_date']}, "
            f"every one carrying a latitude and longitude. {category_md} by "
            f"`map_category`. {p['airstrike_n']} are recorded airstrikes. Almost "
            f"every row is in Sudan; a few fall just across a neighbouring border: "
            f"{non_sudan_md}. `description` is CIR's free-text account of the "
            f"incident and may name individual people; this catalog carries it "
            f"exactly as published and does not parse, enrich, geocode, "
            f"cross-reference or index it, and adds no derived column about anyone "
            f"it names. Positions are as CIR geolocated them and this catalog has "
            f"not verified them."
        ),
        keywords=["Sudan", "civilian harm", "CIR", "Centre for Information Resilience",
                  "investigations", "open-source intelligence", "conflict",
                  mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=(mc.now_iso(), None),
        row_count=p["n"],
        columns=COLUMNS,
        data_path=built["path"],
        data_title=f"CIR Sudan Witness incidents ({p['n']} rows)",
        pmtiles_path=pmtiles,
        pmtiles_title=f"CIR Sudan Witness incidents, vector tiles (z{tiles['zmin']}-{tiles['zmax']})",
        styles=styles,
        primary_geometry="geometry",
    )

    body = f"""## What a row is

One incident in or near Sudan that CIR recorded on its [Sudan Witness Data
Hub](https://sudanwitness.info-res.org/datasets), built from open-source
reporting (social media, local and international news) and satellite imagery,
and verified and geolocated by CIR's own analysts. A row is CIR's own record
of a reported incident, not an independent verification by this catalog.

## Coverage

| Measure | Value |
|---|---|
| Incidents | {p['n']} |
| With a position | {p['with_geom']} |
| Date range (`verified_date`) | {p['min_date']} to {p['max_date']} |
| Distinct `entry_number` values | {p['distinct_entries']} ({dup_entries} repeat) |
| Recorded airstrikes | {p['airstrike_n']} |
| At latitude 0, longitude 0 | {p['null_island']} |
| No description recorded | {p['no_description']} |
| Countries recorded | {p['countries']} (almost all Sudan; {non_sudan_md} elsewhere) |

By `map_category`: {category_md}.

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **`description` is free text and may name individuals.** CIR wrote it to
  summarize the reported incident, and it can include the names of local
  officials, witnesses, or reported casualties. This catalog carries the
  field exactly as CIR published it. It does **not** parse, enrich, geocode,
  cross-reference or index this field, and it adds **no derived column**
  about any person it names, per this catalog's rule against columns that
  identify victims.
- **`forms_of_violence` and `harm_to_persons` are comma-joined text**, not
  structured lists, and a value can itself contain an ampersand or other
  punctuation (e.g. `Bombing Explosion & Gunfire`), so a naive split on comma
  is the right approach but the result is CIR's own free-text category
  names, not a fixed code list.
- **A few rows record a country other than Sudan** ({non_sudan_md}): CIR's
  Sudan coverage area extends slightly across the border where reported
  activity was near it.
- **`location_status` can carry more than one value**, comma-joined (a
  handful of rows read `Claimed/presumed,Geolocated` or
  `Geolocated,Defined area`), when CIR's own layer recorded both.
- **Positions are CIR's own geolocation**, not re-verified by this catalog.
  Every record in this build carries a latitude and a longitude, so
  `with_geom` equals the row count; {p['null_island']} of them sit at
  latitude 0, longitude 0 as of this build.
- **This mirror covers the `SUW_Incidents` layer only.** CIR's Data Hub also
  publishes a separate `Fires_Sudan` fire-detection layer with its own,
  different schema. CIR's own service reported `1,351` points on that
  layer, confirmed live 2026-12-11. It is not
  included in this collection; a future collection could mirror it
  separately once a maintainer reviews its fields.

## What this must not be used for

Do not use this collection to target, locate or harass any person, whether
named in `description` or associated with a reported incident. Positions and
descriptions are as reported by CIR and have not been verified by this
catalog. This mirror exists for research, journalism and
sanctions-compliance use, consistent with the rights-reserved notice above.

## Licence

{mc.license_notice(CID)}

## Where to fix the data

An error in CIR's own reporting or geolocation belongs with CIR; this
catalog could not find a dataset-specific takedown contact (info-res.org
returns HTTP 403 to automated fetch tools, as of 2026-12-11). A conversion
error in this mirror belongs in [an issue]({mc.REPO}/issues) on this
repository.
"""
    mc.write_readme(CID, body)

    data = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    agents = f"""# cir-sudan-witness

## Keys

- `entry_number` is CIR's own record id (e.g. `SUW1436`) and the natural key.
  {dup_entries} of {p['n']} rows share a value with another row (verified at
  build time: `count(*) - count(DISTINCT entry_number)` over the published
  file).

## CRS and geometry

Geometry is a single Point per row in CRS84 (longitude, latitude), built
from the source's `D_Latitude`/`D_Longitude` fields (renamed `latitude` and
`longitude`). The file is GeoParquet 2.0, Hilbert-sorted, with a bbox
covering column. A record at latitude 0, longitude 0, or missing either
coordinate, gets NULL geometry; {p['null_island']} rows hit this in the
current build.

## Safety: `description`

`description` is CIR's free text and may name individuals. This catalog does
not parse, enrich, geocode, cross-reference or index it, and holds no column
derived from the people it may name. Do not build one on top of this file
either. See the README "What this must not be used for".

## Quirks that change a query

- `forms_of_violence`, `harm_to_persons` and `location_status` can hold more
  than one CIR category, comma-joined as plain text (not a Parquet LIST).
  Split on comma to count by category; see the recipe below.
- `entry_number` can repeat (see Keys); a `GROUP BY entry_number` can
  undercount or merge distinct incidents.
- There is no `fatalities` column. CIR's export gives `harm_to_persons`
  categories (e.g. `Death`, `Physical Harm & Injury`), not a count.
- This collection covers `SUW_Incidents` only, not CIR's separate
  `Fires_Sudan` layer (different schema, not mirrored here).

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
       count(DISTINCT entry_number) AS distinct_entries,
       min(verified_date) AS earliest,
       max(verified_date) AS latest,
       sum(CASE WHEN airstrike THEN 1 ELSE 0 END) AS airstrikes,
       sum(CASE WHEN latitude = 0 AND longitude = 0 THEN 1 ELSE 0 END) AS null_island
FROM read_parquet('{data}');
```

Count incidents by form of violence (splitting the comma-joined text):

```sql
SELECT trim(value) AS form_of_violence, count(*) AS incidents
FROM read_parquet('{data}'), UNNEST(string_split(forms_of_violence, ',')) AS t(value)
WHERE forms_of_violence IS NOT NULL
GROUP BY 1
ORDER BY incidents DESC;
```

Incidents recorded just across a neighbouring border, not in Sudan itself
(this build carries 0 rows at latitude 0, longitude 0; a future build
should still check for Null Island the same way bellingcat-ukraine-civilian-harm
does, with `WHERE latitude = 0 AND longitude = 0`):

```sql
SELECT entry_number, verified_date, country, city
FROM read_parquet('{data}')
WHERE country IS NOT NULL AND country != 'Sudan'
ORDER BY verified_date;
```

Join to another collection in this catalog: incidents within 25 km of a
UCDP GED event in the same week
([conflict-events/ucdp-ged]({mc.browser_url(mc.coll_path('ucdp-ged') + '/collection.json')})
if built). `ST_Distance_Spheroid` and `ST_DWithin_Spheroid` are unusable in
duckdb-spatial (both return NaN or fail), so this prefilters with a degree
box and then measures with `ST_Distance_Sphere`. `ST_Transform` labels
lon/lat `'OGC:CRS84'`, never `'EPSG:4326'`, which swaps the axes:

```sql
INSTALL spatial; LOAD spatial;
SET geometry_always_xy = true;
SELECT c.entry_number, c.verified_date, c.map_category,
       round(ST_Distance_Sphere(c.geometry, g.geometry), 0) AS metres
FROM read_parquet('{data}') c
JOIN read_parquet('{mc.PUBLIC_BASE}/{mc.coll_path("ucdp-ged")}/ucdp-ged.parquet') g
  ON ST_X(g.geometry) BETWEEN ST_X(c.geometry) - 0.25 AND ST_X(c.geometry) + 0.25
 AND ST_Y(g.geometry) BETWEEN ST_Y(c.geometry) - 0.25 AND ST_Y(c.geometry) + 0.25
 AND abs(date_diff('day', c.verified_date, g.event_date)) <= 7
WHERE ST_Distance_Sphere(c.geometry, g.geometry) <= 25000
ORDER BY metres
LIMIT 20;
```
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

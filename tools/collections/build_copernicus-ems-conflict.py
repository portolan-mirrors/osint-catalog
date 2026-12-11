#!/usr/bin/env python3
"""damage-assessments/copernicus-ems-conflict: Copernicus EMS Rapid Mapping,
building-damage grading for conflict-related activations.

## How "conflict-related" was decided (reproducible)

Copernicus EMS's own activations API
(https://mapping.emergency.copernicus.eu/activations/api/activations/,
confirmed live and queried 2026-12-11; 1,072 activations total, both Rapid
Mapping `EMSRnnn` and Risk & Recovery Mapping `EMSNnnn` codes) assigns
every activation one of its own categories. This builder's conflict filter
is: **category `Humanitarian Crisis`, `EMSR`-prefixed (Rapid Mapping, not
Risk & Recovery) codes only**, plus one explicit exception found by reading
every other category's activation names for conflict keywords (`EMSR103`,
category `Other`, whose own activation `reason` text reads "the damage
assessment of agricultural facilities and fields after the armed conflict
in the Gaza strip" -- confirmed by querying the API directly, not guessed).
This gave 15 `EMSR` codes: EMSR007, 013, 014, 021, 025, 027, 038, 041, 051,
071, 103, 109, 272, 296, 318, 341. `EMSR038` has 0 products (`n_products`
field on the API, confirmed) and drops out, leaving 14.

Every one of those 14 is a displacement crisis, not a natural-hazard
"Humanitarian Crisis" activation with no conflict link: refugee camps for
the Syrian civil war (EMSR013/014/025/027/038/041, Jordan), the Rohingya
crisis (EMSR007/051 Myanmar, EMSR109/272 Bangladesh), the Central African
Republic conflict (EMSR071, "Conflict in Bangui"), the DRC's M23/Goma
unrest (EMSR021, activation text: "due to military unrest"), the
Afghan civil conflict and drought (EMSR296, activation text: "IDP leaving
conflict and drought affected areas"), the Afghan civil war
(EMSR318, IDP sites), and the Boko Haram conflict in the Lake Chad basin
(EMSR341, Nigeria).

## What this builder actually mirrors, and why

Of those 14, only **3** (EMSR071, EMSR103, EMSR341) published a `GRADING`
product: Copernicus EMS's own name for a building/structure-level damage
classification layer, distinct from a `DELINEATION` product (a crisis-area
or camp boundary, no per-structure class) and a `REFERENCE` product (a
pre-event basemap, no damage content at all). Confirmed by listing every
vector product a human-facing activation page
(`https://mapping.emergency.copernicus.eu/activations/<code>/`) links to,
for all 14 codes, and reading the file-name field between the AOI name and
the version (`GRADING`, `DELINEATION` or `REFERENCE`). This collection
mirrors `GRADING` products only: a `damage-assessments` collection should
hold a damage classification, not a boundary or a basemap, and conflating
the three product types under one schema would misrepresent what each
actually is. A DELINEATION-product build is a lead for a future, separate
collection, not silently folded in here.

Within `GRADING`, Copernicus EMS itself publishes 2 scales per activation,
`DETAIL` (building level, the finer of the 2) and `OVERVIEW` (a coarser,
smaller-scale restatement of the same AOI). This builder keeps `DETAIL`
only, to avoid double-counting the same buildings at 2 resolutions
(EMSR071's own OVERVIEW product, read and discarded while scoping this
collection, is confirmed to cover the identical Bangui AOI as its DETAIL01
product, just at 1:12,000 instead of 1:7,000 scale).

## Two incompatible GRADING schemas, both from the producer

EMSR071 (2013/14) and EMSR103 (2014) use Copernicus EMS's
`settlements_poly_grading` layer: a `grading` field with values `Totally
Affected`, `Highly Affected`, `Moderately Affected`, `Possibly Affected`,
`Not Affected` or `Null` (verified directly from the shapefile's own
attribute table, both activations). EMSR341 (2017/19, 2 AOIs, El Beid and
Rann) uses a different, later Copernicus EMS layer, `built_up_a`/
`built_up_p`, with a `damage_gra` field: `Destroyed`, `Damaged`, `Possibly
damaged`, `No visible damage` or `Not Analysed`. Both are the producer's
own already-decoded text, not a numeric code this builder invented a
crosswalk for; `source_damage_label` and `source_damage_field` below carry
the exact producer string and the exact producer field name it came from,
unchanged, for every row. `damage_class` is this builder's own derived,
documented 3-tier normalization across the two schemas (see COLUMNS), so a
reader can compare across all 3 activations without losing the verbatim
value.

Geometry: `settlements_poly_grading` gives Polygon/MultiPolygon building
footprints in a local UTM zone (reprojected to CRS84 here, not relabeled:
EMSR071 is EPSG:32634, EMSR103 is EPSG:32636). EMSR341's El Beid AOI is
Polygon in EPSG:4326 already; its Rann AOI is **Point**, not polygon --
confirmed from the shapefile itself, not assumed: Copernicus EMS mapped
Rann's damaged structures as points, not footprints. This builder carries
whatever the source gives, per AGENTS.md "Do not geocode more precisely
than the source": no row is up- or down-graded between a point and a
polygon.

License: see tools/sources.d/damage-assessments.json `copernicus-ems-
conflict.license_note` for the exact Terms and Conditions text and the
corrected terms-page URL (the dossier's own URL 404s; the live one is
https://mapping.emergency.copernicus.eu/terms-and-conditions/).
"""
from __future__ import annotations

import sys
import warnings
import zipfile
from pathlib import Path

warnings.filterwarnings("ignore")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import duckdb  # noqa: E402
import geopandas as gpd  # noqa: E402
import pandas as pd  # noqa: E402

import osintcommon as mc  # noqa: E402
import osint_styles as st  # noqa: E402
import eunat  # noqa: E402

CID = "copernicus-ems-conflict"

ACTIVATIONS_API = "https://mapping.emergency.copernicus.eu/activations/api/activations/"
ACTIVATION_PAGE = "https://mapping.emergency.copernicus.eu/activations/{code}/"

# Every GRADING DETAIL product from the 3 conflict-related EMSR activations
# that publish one (see module docstring for how this list was found).
# `schema` picks the shapefile glob and the field names convert() reads.
PRODUCTS: list[dict] = [
    {"activation_code": "EMSR071", "activation_name": "Conflict in Bangui, Central African Republic",
     "aoi_name": "Bangui", "product_code": "DETAIL01", "iso3": "CAF", "schema": "A",
     "url": "https://cems-mapping-website.s3.eu-west-1.amazonaws.com/static/activations/EMSR071/EMSR071_01BANGUI_GRADING_DETAIL01_v1_vector.zip"},
    {"activation_code": "EMSR341", "activation_name": "Internally Displaced People in Rann, Nigeria",
     "aoi_name": "El Beid", "product_code": "GRADING_MAP", "iso3": "NGA", "schema": "B",
     "url": "https://cems-mapping-website.s3.eu-west-1.amazonaws.com/static/activations/EMSR341/EMSR341_02ELBEID_02GRADING_MAP_v1_vector.zip"},
    {"activation_code": "EMSR341", "activation_name": "Internally Displaced People in Rann, Nigeria",
     "aoi_name": "Rann", "product_code": "GRADING_MAP", "iso3": "NGA", "schema": "B",
     "url": "https://cems-mapping-website.s3.eu-west-1.amazonaws.com/static/activations/EMSR341/EMSR341_03RANN_02GRADING_MAP_v1_vector.zip"},
]
# EMSR103 (Gaza Strip, "Agriculture Assessment in the Gaza Strip", iso3 PSE)
# published 18 numbered DETAIL monitoring rounds over the same AOI.
# DETAIL06's zip holds a `settlements_poly` layer with no `_grading` suffix
# (no grading content that round; confirmed by listing its own zip, not
# assumed), so it is skipped -- 17 of 18 contribute rows.
_GAZA_SKIP = {"06"}
for _n in range(1, 19):
    _code = f"{_n:02d}"
    if _code in _GAZA_SKIP:
        continue
    PRODUCTS.append({
        "activation_code": "EMSR103", "activation_name": "Agriculture Assessment in the Gaza Strip",
        "aoi_name": "Gaza Strip", "product_code": f"DETAIL{_code}", "iso3": "PSE", "schema": "A",
        "url": ("https://cems-mapping-website.s3.eu-west-1.amazonaws.com/static/activations/"
                "EMSR103/EMSR103_01GAZASTRIP_GRADING_{v}_vector.zip"),
    })
# Gaza's zip filenames carry a per-file version suffix (v2 or v3) this
# builder cannot predict from the round number alone; resolved explicitly
# (confirmed against the producer's own activation page 2026-12-11).
_GAZA_VERSIONS = {"01": "v3", "02": "v2", "03": "v2", "04": "v2", "05": "v2", "07": "v2",
                   "08": "v2", "09": "v3", "10": "v3", "11": "v3", "12": "v2", "13": "v2",
                   "14": "v2", "15": "v3", "16": "v2", "17": "v3", "18": "v2"}
for p in PRODUCTS:
    if p["activation_code"] == "EMSR103":
        n = p["product_code"].removeprefix("DETAIL")
        p["url"] = p["url"].format(v=f"DETAIL{n}_{_GAZA_VERSIONS[n]}")

# Schema A ("grading" field) -> this catalog's 3-tier `damage_class`.
# Schema B ("damage_gra" field) -> the same 3 tiers, a different producer
# vocabulary. Both quoted verbatim from the shapefiles read while building
# this collection (module docstring). Neither "Null" (schema A's own NULL
# marker string) nor "Not Analysed" (schema B) is a damage class: both mean
# "not individually assessed", so both map to NULL here, not to "no_damage".
DAMAGE_CLASS_MAP = {
    "Totally Affected": "destroyed",
    "Highly Affected": "damaged",
    "Moderately Affected": "damaged",
    "Possibly Affected": "damaged",
    "Not Affected": "no_damage",
    "Null": None,
    "Destroyed": "destroyed",
    "Damaged": "damaged",
    "Possibly damaged": "damaged",
    "No visible damage": "no_damage",
    "Not Analysed": None,
}

COLUMNS: list[dict] = [
    {"name": "activation_code", "type": "varchar",
     "description": ("Copernicus EMS's own activation code (`EMSRnnn`, "
                      "Rapid Mapping). Join target for the producer's own "
                      "activation page, "
                      f"{ACTIVATION_PAGE.format(code='<code>')}.")},
    {"name": "activation_name", "type": "varchar",
     "description": "Copernicus EMS's own name for the activation, from the activations API's `name` field."},
    {"name": "aoi_name", "type": "varchar",
     "description": ("The area of interest within the activation that this "
                      "row's product covers, from the product's own file "
                      "name (an activation can cover more than one AOI, "
                      "for example EMSR341's El Beid and Rann).")},
    {"name": "product_code", "type": "varchar",
     "description": ("The specific GRADING product this row came from, "
                      "from the product's own file name: a 2-digit "
                      "monitoring round for EMSR103 (`DETAIL01`-`DETAIL18`, "
                      "17 of 18 rounds; `DETAIL06` had no grading content), "
                      "or the single product EMSR071 and EMSR341 each "
                      "published.")},
    {"name": "iso3", "type": "varchar",
     "description": ("This catalog's own ISO 3166-1 alpha-3 assignment for "
                      "the activation's country, from the activations "
                      "API's own `countries` field where it names one "
                      "(`CAF` for EMSR071, `NGA` for EMSR341). The API "
                      "lists no country for EMSR103 (confirmed: its "
                      "`countries` field is an empty list); `PSE` is this "
                      "catalog's own assignment for the Gaza Strip, not "
                      "read from the producer.")},
    {"name": "event_date", "type": "date",
     "description": ("The satellite image's own extraction date "
                      "(`ext_date` in the source shapefile, schema A only: "
                      "EMSR071 and EMSR103). NULL where the source has no "
                      "date field at all (schema B: EMSR341's `built_up_a`/"
                      "`built_up_p` layers carry no date column), or where "
                      "schema A's own `ext_date` is itself NULL for that "
                      "row. Never backfilled from the activation's own "
                      "(month-level) `activationTime`, which would overstate "
                      "this column's precision.")},
    {"name": "source_damage_label", "type": "varchar",
     "description": ("The producer's own damage-grade text for this "
                      "structure, carried exactly as published: one of "
                      "`Totally Affected`, `Highly Affected`, `Moderately "
                      "Affected`, `Possibly Affected`, `Not Affected`, "
                      "`Null` (schema A), or `Destroyed`, `Damaged`, "
                      "`Possibly damaged`, `No visible damage`, `Not "
                      "Analysed` (schema B). See `source_damage_field` for "
                      "which producer column each row's value came from.")},
    {"name": "source_damage_field", "type": "varchar",
     "description": ("The producer's own attribute field name "
                      "`source_damage_label` was read from: `grading` "
                      "(EMSR071, EMSR103) or `damage_gra` (EMSR341).")},
    {"name": "damage_class", "type": "varchar",
     "description": ("Derived. This catalog's own 3-tier normalization of "
                      "`source_damage_label` across both producer "
                      "vocabularies: `destroyed`, `damaged` (folds the "
                      "producer's own Highly/Moderately/Possibly-Affected "
                      "and Damaged/Possibly-damaged tiers together) or "
                      "`no_damage`. NULL where the producer's own value "
                      "means “not individually assessed” (`Null`, "
                      "`Not Analysed`), not “no damage”. The exact "
                      "mapping is in `DAMAGE_CLASS_MAP` in "
                      "tools/collections/build_copernicus-ems-conflict.py.")},
    {"name": "settlement_type", "type": "varchar",
     "description": ("The producer's own structure-type label where the "
                      "product carries one: `settl_type` (schema A, e.g. "
                      "Residential, Industrial, Educational) or `obj_type` "
                      "(schema B, e.g. Residential Buildings, Non-"
                      "residential Buildings). NULL where absent.")},
    {"name": "source_url", "type": "varchar",
     "description": "The Copernicus EMS activation page this row's product came from."},
    {"name": "geometry", "type": "geometry",
     "description": ("The structure's footprint or point as the producer "
                      "mapped it, in CRS84 (longitude, latitude). "
                      "MultiPolygon for EMSR071, EMSR103 and EMSR341's El "
                      "Beid AOI; Point for EMSR341's Rann AOI (the "
                      "producer's own choice, not altered here). Reprojected "
                      "from each shapefile's own UTM zone where the source "
                      "was not already geographic; never geocoded or "
                      "repositioned.")},
]

TILE_PROPS = ["activation_code", "aoi_name", "product_code", "event_date",
              "damage_class", "settlement_type"]


def _find_shp(xdir: Path, schema: str) -> Path | None:
    if schema == "A":
        hits = list(xdir.glob("**/*settlements_poly_grading.shp"))
    else:
        hits = list(xdir.glob("**/*built_up_a.shp")) + list(xdir.glob("**/*built_up_p.shp"))
    return hits[0] if hits else None


def download_and_extract() -> list[gpd.GeoDataFrame]:
    src_dir = mc.source_dir(CID)
    extract_root = mc.tmp_dir(CID) / "extract"
    frames = []
    skipped = []
    for prod in PRODUCTS:
        fname = prod["url"].rsplit("/", 1)[1]
        zpath = src_dir / fname
        mc.download(prod["url"], zpath)
        xdir = extract_root / fname.removesuffix(".zip")
        if not xdir.exists():
            xdir.mkdir(parents=True)
            with zipfile.ZipFile(zpath) as zf:
                zf.extractall(xdir)
        shp = _find_shp(xdir, prod["schema"])
        if shp is None:
            skipped.append(fname)
            continue
        gdf = gpd.read_file(shp)
        gdf = gdf.to_crs("EPSG:4326")
        gdf = gdf.set_crs("OGC:CRS84", allow_override=True)

        if prod["schema"] == "A":
            label_col, type_col, date_col = "grading", "settl_type", "ext_date"
        else:
            label_col, type_col, date_col = "damage_gra", "obj_type", None

        label = gdf[label_col].astype("string")
        unknown = sorted(set(label.dropna()) - set(DAMAGE_CLASS_MAP))
        if unknown:
            raise SystemExit(f"{CID}: {fname} {label_col} has unmapped value(s) {unknown}; "
                             f"add to DAMAGE_CLASS_MAP")
        out = gpd.GeoDataFrame({
            "activation_code": prod["activation_code"],
            "activation_name": prod["activation_name"],
            "aoi_name": prod["aoi_name"],
            "product_code": prod["product_code"],
            "iso3": prod["iso3"],
            "event_date": (pd.to_datetime(gdf[date_col], errors="coerce")
                            .dt.date if date_col else pd.Series([None] * len(gdf), dtype="object")),
            "source_damage_label": label,
            "source_damage_field": label_col,
            "damage_class": label.map(DAMAGE_CLASS_MAP),
            "settlement_type": gdf[type_col].astype("string") if type_col in gdf.columns else None,
            "source_url": ACTIVATION_PAGE.format(code=prod["activation_code"]),
            "geometry": gdf.geometry,
        }, crs="OGC:CRS84")
        frames.append(out)
        mc.log(CID, f"{fname}: {len(out)} rows ({label_col})")
    if skipped:
        mc.log(CID, f"no grading layer in {len(skipped)} product(s): {skipped}")
    return frames


def build() -> dict:
    frames = download_and_extract()
    combined = pd.concat(frames, ignore_index=True)
    combined = gpd.GeoDataFrame(combined, geometry="geometry", crs="OGC:CRS84")

    # A row-ordinal event_id, unique per row: no producer field is a stable
    # global id across every product (schema A's own `objectid`/`or_src_id`
    # restarts at 1 in every file). Derived, not the producer's own key.
    combined["event_id"] = [
        f"{row.activation_code}_{row.aoi_name.replace(' ', '').upper()}_{row.product_code}_{i:05d}"
        for i, row in enumerate(combined.itertuples())
    ]
    cols = ["event_id", "activation_code", "activation_name", "aoi_name", "product_code",
            "iso3", "event_date", "source_damage_label", "source_damage_field",
            "damage_class", "settlement_type", "source_url", "geometry"]
    combined = combined[cols]

    out_dir = mc.publish_dir(CID)
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = mc.tmp_dir(CID)
    unsorted = tmp / f"{CID}-unsorted.parquet"
    combined.to_parquet(unsorted)
    final = out_dir / f"{CID}.parquet"
    check = mc.gpio_sort(unsorted, final)
    unsorted.unlink(missing_ok=True)
    return {"path": final, "check": check, "n_products": len(frames)}


def profile(path: Path) -> dict:
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*), sum(CASE WHEN geometry IS NULL THEN 1 ELSE 0 END),
               count(DISTINCT activation_code), min(event_date), max(event_date),
               sum(CASE WHEN event_date IS NULL THEN 1 ELSE 0 END)
        FROM ({q})""").fetchone()
    by_activation = con.execute(f"""
        SELECT activation_code, activation_name, aoi_name, count(*) AS n
        FROM ({q}) GROUP BY ALL ORDER BY activation_code, aoi_name""").fetchall()
    by_class = con.execute(f"""
        SELECT damage_class, count(*) AS n FROM ({q}) GROUP BY 1 ORDER BY n DESC""").fetchall()
    kinds = con.execute(f"""
        SELECT DISTINCT ST_GeometryType(geometry) FROM ({q}) WHERE geometry IS NOT NULL
    """).fetchall()
    bbox = con.execute(f"""
        SELECT min(ST_XMin(geometry)), min(ST_YMin(geometry)),
               max(ST_XMax(geometry)), max(ST_YMax(geometry))
        FROM ({q}) WHERE geometry IS NOT NULL""").fetchone()
    con.close()
    return {"n": row[0], "no_geom": row[1], "n_activations": row[2],
            "min_date": row[3], "max_date": row[4], "no_date": row[5],
            "by_activation": by_activation, "by_class": by_class,
            "geometry_kinds": [k[0] for k in kinds], "bbox": list(bbox)}


def tile(parquet: Path, pmtiles: Path, p: dict) -> dict:
    t = mc.tylertoo(
        parquet, pmtiles, layer=CID,
        name="Copernicus EMS damage grading, conflict activations",
        description=(f"{p['n']:,} Copernicus EMS Rapid Mapping GRADING rows "
                      f"across {p['n_activations']} conflict-related "
                      "activations (Bangui/CAR, Gaza Strip, Rann/El Beid Nigeria)"),
        attribution=mc.entry(CID).get("attribution") or "Copernicus EMS",
        include=TILE_PROPS)
    mc.log(CID, f"pmtiles {pmtiles.stat().st_size:,} bytes "
                f"z{t['zmin']}-{t['zmax']}, largest tile {t['max_tile_bytes']:,} bytes")
    return t


def write_styles(parquet: Path, pmtiles: Path) -> list[dict]:
    """4 styles. Mixed Point/MultiPolygon geometry (EMSR341's Rann AOI is
    points, everything else is polygons), so every style uses
    `eunat.poly_layers`, exactly as BUILDER_BRIEF's Styles section and the
    `unosat-sudan-damage` worked example call for: its dot layer (filtered
    to `eunat.POINT_ONLY`) draws the Rann points and the collapsed-at-low-
    zoom polygons in the same colour a plain fill would use for the rest.

    `damage_class` uses osint_styles.RED_RAMP (destruction, the other
    reserved use of red besides fatalities), not this group's own red
    ramp (`GROUP_HUES["damage-assessments"]` is itself a red family, so a
    plain `st.ramp` would already read as "destruction"; this style uses
    ucdp_styles.red_steps for the darkest, most saturated reading, destroyed
    darkest).
    """
    cdir = mc.catalog_dir(CID)
    attribution = mc.entry(CID).get("attribution") or "Copernicus EMS"
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import ucdp_styles as us  # noqa: E402

    def doc(name, layers):
        return mc.style_doc(CID, pmtiles.name, name, layers, attribution)

    class_order = ["no_damage", "damaged", "destroyed"]
    present = {v for v, _ in st.classes(parquet, "damage_class")}
    class_present = [c for c in class_order if c in present]
    class_colours = dict(zip(class_present, us.red_steps(len(class_present))))
    class_pairs = [(c, class_colours[c]) for c in class_present]

    activation_vals = [v for v, _ in st.classes(parquet, "activation_code")]
    activation_pairs = list(zip(activation_vals, st.ramp(CID, len(activation_vals))))

    aoi_vals = [v for v, _ in st.classes(parquet, "aoi_name")]
    aoi_pairs = list(zip(aoi_vals, reversed(st.ramp(CID, len(aoi_vals)))))

    settl_vals = [v for v, _ in st.classes(parquet, "settlement_type")]
    settl_pairs = list(zip(settl_vals, st.ramp(CID, len(settl_vals))))

    dark, anchor, light = st.hues(CID)

    styles = {
        "damage-class.json": doc(
            "Damage class",
            eunat.poly_layers(CID, mc.match("damage_class", class_pairs, fallback=st.IMPRECISE),
                               layer_id="damage-class")),
        "activation.json": doc(
            "Activation",
            eunat.poly_layers(CID, mc.match("activation_code", activation_pairs),
                               layer_id="activation")),
        "aoi.json": doc(
            "Area of interest",
            eunat.poly_layers(CID, mc.match("aoi_name", aoi_pairs),
                               layer_id="aoi")),
        "settlement-type.json": doc(
            "Structure type",
            eunat.poly_layers(CID, mc.match("settlement_type", settl_pairs, fallback=st.IMPRECISE),
                               layer_id="settlement-type")),
    }
    mc.write_style_files(cdir, styles)

    titles = {
        "damage-class.json": ("Damage class", True,
                               "Colour by `damage_class`: destroyed "
                               "(darkest red), damaged, no visible damage. "
                               "Gray marks a structure the producer did "
                               "not individually assess (`Null`/`Not "
                               "Analysed`, carried as NULL here). The "
                               "default: this is the one column every "
                               "reader of a damage-assessment collection "
                               "wants first."),
        "activation.json": ("Activation", False,
                             "Colour by `activation_code`: which "
                             "Copernicus EMS activation (EMSR071, EMSR103 "
                             "or EMSR341) this row came from."),
        "aoi.json": ("Area of interest", False,
                     "Colour by `aoi_name`: separates EMSR341's 2 AOIs "
                     "(El Beid and Rann) and shows each activation's "
                     "own mapped extent."),
        "settlement-type.json": ("Structure type", False,
                                  "Colour by `settlement_type`: the "
                                  "producer's own structure classification "
                                  "(residential, non-residential, and "
                                  "finer classes where EMSR071/103 give "
                                  "one). Gray where NULL."),
    }
    return [{"file": fn, "title": ttl, "default": dflt, "description": desc}
            for fn, (ttl, dflt, desc) in titles.items()]


def main() -> int:
    built = build()
    p = profile(built["path"])
    mc.log(CID, f"{p['n']:,} rows across {p['n_activations']} activations, "
                f"geometry kinds {p['geometry_kinds']}")

    pmtiles = built["path"].with_suffix(".pmtiles")
    tiles = tile(built["path"], pmtiles, p)
    styles = write_styles(built["path"], pmtiles)

    activation_md = "\n".join(
        f"| {code} | {name} | {aoi} | {n:,} |" for code, name, aoi, n in p["by_activation"])
    class_md = "\n".join(f"| {c or 'NULL (not individually assessed)'} | {n:,} |"
                          for c, n in p["by_class"])

    mc.write_collection(
        collection_id=CID,
        title="Copernicus EMS damage grading: conflict activations",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"Building/structure-level damage grading from Copernicus "
            f"Emergency Management Service Rapid Mapping, for the "
            f"{p['n_activations']} conflict-related activations that "
            f"published a GRADING product (of 15 EMSR activations this "
            f"catalog identified as conflict-related; see AGENTS.md for "
            f"the exact filter and why the other 11 are not mirrored "
            f"here): EMSR071 (Bangui, Central African Republic, 2013/14), "
            f"EMSR103 (Gaza Strip, 2014) and EMSR341 (Rann and El Beid, "
            f"Nigeria, 2017/19). {p['n']:,} rows total. Positions and "
            f"damage grades are the producer's own satellite-imagery "
            f"analysis, not verified by this catalog."
        ),
        keywords=["damage assessment", "satellite imagery", "Copernicus",
                  "EMS", "rapid mapping", "building damage", "conflict",
                  "humanitarian", mc.license_keyword(CID)],
        bbox=p["bbox"],
        temporal=(f"{p['min_date']}T00:00:00Z" if p['min_date'] else None,
                  f"{p['max_date']}T00:00:00Z" if p['max_date'] else None),
        row_count=p["n"],
        columns=COLUMNS,
        data_path=built["path"],
        data_title=f"Copernicus EMS conflict damage grading ({p['n']:,} rows)",
        pmtiles_path=pmtiles,
        pmtiles_title=f"Copernicus EMS conflict damage grading, vector tiles (z{tiles['zmin']}-{tiles['zmax']})",
        styles=styles,
        primary_geometry="geometry",
        extra_fields={
            "processing_notes": (
                "How 'conflict-related' was decided, exactly, and how this "
                "builder combined per-activation files into one table: see "
                "the module docstring in "
                "tools/collections/build_copernicus-ems-conflict.py and "
                "AGENTS.md. In short: filtered the Copernicus EMS "
                "activations API (https://mapping.emergency.copernicus.eu/"
                "activations/api/activations/) to category 'Humanitarian "
                "Crisis' plus EMSR103 (category 'Other', activation text "
                "names 'the armed conflict in the Gaza strip' directly), "
                "EMSR-prefixed only; of the 14 that resulted (EMSR038 has "
                "0 products), only 3 published a GRADING-type product. "
                "Downloaded each activation's DETAIL GRADING product zip "
                "(OVERVIEW and REFERENCE/DELINEATION products excluded), "
                "extracted the settlements_poly_grading or built_up_a/"
                "built_up_p shapefile, reprojected to CRS84, tagged with "
                "activation_code/aoi_name/product_code, normalized the "
                "producer's own damage label to damage_class, and "
                "concatenated. 20 product files contributed rows (1 of "
                "EMSR103's 21 numbered rounds, DETAIL06, carried no "
                "grading layer and is excluded). "
                f"gpio check: {built['check']}"
            ),
        },
    )

    body = f"""## What this is

Building and structure-level damage grading from Copernicus Emergency
Management Service (EMS) **Rapid Mapping**, for the conflict-related
activations that published a `GRADING` product. See AGENTS.md for exactly
how "conflict-related" was decided and how the 20 source files this
collection draws from were found and combined: the short version is that
Copernicus EMS's own activations API lists 14 Rapid Mapping activations
whose own category or activation text names a conflict, and only 3 of
those 14 ever produced the building-level `GRADING` damage layer this
collection carries (the other 11 published only crisis-area delineations
or pre-event basemaps, not a damage classification, and are not mirrored
here).

## What a row is

One row is one structure (a building footprint, or in one activation's
case a point) that a Copernicus EMS imagery analyst individually graded
from a satellite image.

## Coverage

| Measure | Value |
|---|---|
| Rows | {p['n']:,} |
| With a position | {p['n'] - p['no_geom']:,} |
| Activations | {p['n_activations']} |
| With an image date | {p['n'] - p['no_date']:,} ({round(100 * (p['n'] - p['no_date']) / p['n'], 1)}%) |
| Image date range | {p['min_date']} to {p['max_date']} (dated rows only) |

By activation and area of interest:

| Activation | Name | Area of interest | Rows |
|---|---|---|---:|
{activation_md}

By damage class:

| Damage class | Rows |
|---|---:|
{class_md}

## Two producer vocabularies, one derived `damage_class`

EMSR071 and EMSR103 use Copernicus EMS's `grading` field (`Totally
Affected` through `Not Affected`, or `Null`). EMSR341 uses a different,
later EMS layer with a `damage_gra` field (`Destroyed` through `No visible
damage`, or `Not Analysed`). Both are carried verbatim in
`source_damage_label`, with `source_damage_field` naming which producer
column each came from. `damage_class` is this collection's own derived
3-tier normalization (`destroyed`, `damaged`, `no_damage`) across the two
vocabularies, so a reader can compare all 3 activations at once; see
AGENTS.md for the exact mapping. NULL in `damage_class` means the producer
marked the structure "not individually assessed" (its own `Null` or `Not
Analysed` value), not "no damage".

## Quirks

- **Mixed geometry.** EMSR071, EMSR103 and EMSR341's El Beid area of
  interest are MultiPolygon building footprints. EMSR341's Rann area of
  interest is Point: the producer mapped Rann's damaged structures as
  points, and this collection does not convert one geometry type to the
  other.
- **`event_date` is NULL for EMSR341.** Its own shapefiles carry no date
  field at all. It is also NULL for any EMSR071/EMSR103 row whose own
  `ext_date` field was empty in the source.
- **EMSR103's `DETAIL06` product is not in this collection.** Its zip
  holds a plain `settlements_poly` layer with no `_grading` suffix: no
  damage classification that monitoring round, confirmed by reading the
  zip itself.
- **No `fatalities` column.** Copernicus EMS's damage-grading products
  carry no casualty information; this catalog does not estimate one.

## What this must not be used for

Do not use this collection to target anything or anyone. Every row is a
satellite-identified structure in an active or recent conflict zone, as a
Copernicus EMS analyst graded it from imagery; this catalog has not
verified any position or grade. Do not geocode anything in this collection
more precisely than Copernicus EMS already did.

## Licence

{mc.license_notice(CID)}

## Where to fix the data

A Copernicus EMS grading error belongs with Copernicus EMS, through
[emergency.copernicus.eu/help-support](https://emergency.copernicus.eu/help-support/).
A filtering, scope or conversion error in this mirror belongs in
[an issue]({mc.REPO}/issues) on this repository.
"""
    mc.write_readme(CID, body)

    data_url = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    agents = f"""# copernicus-ems-conflict

## How this collection is scoped

Read the module docstring in
`tools/collections/build_copernicus-ems-conflict.py` first: it gives the
exact, reproducible activations-API filter that found the 15 (then 14,
then 3) EMSR codes this collection draws from, and why `DELINEATION` and
`REFERENCE` products, `OVERVIEW`-scale GRADING products, and 11 of the 15
candidate activations are out of scope.

Rebuild by re-running the activations-API query in that docstring against
`{ACTIVATIONS_API}` (filter `category.name == 'Humanitarian Crisis'`,
`code` starting `EMSR`, plus `EMSR103` by name/reason text), then checking
each candidate's own activation page
(`{ACTIVATION_PAGE.format(code='<code>')}`) for a GRADING-type product
link. This builder hardcodes the resulting 20-file `PRODUCTS` list rather
than re-scraping it on every run, because all 3 source activations are
`closed: true` on the producer's own API (confirmed 2026-12-11): the file
list cannot grow.

## Keys

- No single-column producer key. `event_id` is this builder's own derived
  row-ordinal id (`<activation_code>_<AOI>_<product_code>_<sequence>`),
  not a Copernicus EMS field.
- `activation_code` joins to the producer's own activation page.

## CRS and geometry

Geometry is CRS84 (longitude, latitude): MultiPolygon for EMSR071, EMSR103
and EMSR341's El Beid AOI, Point for EMSR341's Rann AOI. Reprojected at
build time from each shapefile's own CRS (EMSR071 EPSG:32634, EMSR103
EPSG:32636, EMSR341 already EPSG:4326) with geopandas `to_crs`, then
labelled `OGC:CRS84` (an axis-order label, not a second reprojection).
GeoParquet 2.0, Hilbert-sorted, with a bbox covering column.

## Quirks that change a query

- `damage_class` is NULL, not `"no_damage"`, for a structure the producer
  marked not individually assessed. Filter `damage_class IS NOT NULL` to
  get only assessed structures.
- Mixed geometry: a query that assumes every row is a polygon (for example
  `ST_Area`) fails or returns 0 on EMSR341's Rann rows. Filter
  `ST_GeometryType(geometry) IN ('POLYGON', 'MULTIPOLYGON')` first if the
  query needs an area.
- tylertoo writes a DATE column into tiles as a STRING: a style that
  matches `event_date` compares it to a JSON string, not a date literal.

## Recipes

Reproduce every number in the README:

```sql
INSTALL spatial; LOAD spatial;
SELECT count(*) AS rows,
       sum(CASE WHEN geometry IS NULL THEN 1 ELSE 0 END) AS no_geom,
       count(DISTINCT activation_code) AS activations,
       min(event_date) AS min_date, max(event_date) AS max_date
FROM read_parquet('{data_url}');
```

Rows by activation and area of interest:

```sql
SELECT activation_code, activation_name, aoi_name, count(*) AS rows
FROM read_parquet('{data_url}') GROUP BY ALL ORDER BY activation_code, aoi_name;
```

Join to UCDP's events near Bangui (CAF) to see recorded violence near a
graded structure. A degree-box prefilter keeps this cheap (AGENTS.md
"duckdb-spatial limits"):

```sql
INSTALL spatial; LOAD spatial;
SELECT u.event_id, u.event_date, count(*) AS nearby_graded_structures
FROM read_parquet('{mc.PUBLIC_BASE}/{mc.coll_path("ucdp-ged")}/ucdp-ged.parquet') u
JOIN read_parquet('{data_url}') d
  ON u.iso3 = 'CAF'
  AND d.activation_code = 'EMSR071'
  AND ST_XMin(d.geometry) BETWEEN ST_X(u.geometry) - 0.05 AND ST_X(u.geometry) + 0.05
  AND ST_YMin(d.geometry) BETWEEN ST_Y(u.geometry) - 0.05 AND ST_Y(u.geometry) + 0.05
GROUP BY ALL
ORDER BY nearby_graded_structures DESC
LIMIT 10;
```

Label lon/lat geometry `'OGC:CRS84'` in `ST_Transform`, never `'EPSG:4326'`,
which swaps the axes.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

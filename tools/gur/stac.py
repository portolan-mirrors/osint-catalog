import json
from pathlib import Path

from .meta import (
    BASE as PUBLIC_BASE, CATALOG_TAGLINE, COLLECTIONS, ORDER,
    browser_catalog, browser_collection, columns, row_count,
)

GLOBAL_BBOX = [[-180, -90, 180, 90]]
SPATIAL = {"vessels", "ports", "visits"}
TILED = {"ports", "visits"}
TABLE_EXT = "https://stac-extensions.github.io/table/v1.2.0/schema.json"
VECTOR_EXT = "https://stac-extensions.github.io/vector/v0.1.0/schema.json"
WEB_MAP_LINKS_EXT = "https://stac-extensions.github.io/web-map-links/v1.3.0/schema.json"

PROVIDERS = [
    {"name": "Defence Intelligence of Ukraine (GUR)",
     "roles": ["producer", "licensor"],
     "url": "https://war-sanctions.gur.gov.ua/en/transport/shadow-fleet"},
    {"name": "cholmes", "roles": ["processor"],
     "url": "https://github.com/cholmes/gur-shadow-fleet"},
    {"name": "Source Cooperative", "roles": ["host"],
     "url": "https://source.coop/cholmes/gur-shadow-fleet"},
]

JOIN_KEYS = [
    {"left": "visits.imo", "right": "vessels.imo", "note": "many-to-one"},
    {"left": "visits.port_id", "right": "ports.port_id", "note": "many-to-one"},
    {"left": "masters.vessel_gur_id", "right": "vessels.gur_id", "note": "many-to-one"},
    {"left": "json_extract_string(vessels.ship_owner,'$.company_imo')",
     "right": "companies.company_imo",
     "note": "many-to-one (also commercial_manager, safety_manager)"},
]

def _columns(parquet, name):
    return [{"name": c, "type": t, **({"description": d} if d else {})}
            for c, t, d in columns(parquet, name)]

def _row_count(parquet):
    return row_count(parquet)

def _collection(name, parquet, catalog_dir):
    cols = _columns(parquet, name)
    exts = [TABLE_EXT] + ([VECTOR_EXT] if name in SPATIAL else []) + ([WEB_MAP_LINKS_EXT] if name in TILED else [])
    assets = {
        "data": {"href": f"./{name}.parquet",
                 "type": "application/vnd.apache.parquet",
                 "title": f"{name} table",
                 "roles": ["data"] + (["cloud-optimized"] if name in SPATIAL else [])},
        "documentation": {"href": "./llms.txt", "type": "text/markdown",
                          "title": "Agent/LLM usage guide", "roles": ["documentation"]},
        "readme": {"href": "./README.md", "type": "text/markdown",
                   "title": "Human-readable README", "roles": ["metadata"]},
    }
    pmtiles = (catalog_dir / name / f"{name}.pmtiles")
    if pmtiles.exists():
        assets["tiles"] = {"href": f"./{name}.pmtiles",
                           "type": "application/vnd.pmtiles",
                           "roles": ["visual"]}
    links = [
        {"rel": "root", "href": "../catalog.json", "type": "application/json"},
        {"rel": "parent", "href": "../catalog.json", "type": "application/json"},
        {"rel": "self", "href": f"{PUBLIC_BASE}/{name}/collection.json",
         "type": "application/json"},
        {"rel": "license", "href": "../RIGHTS.md", "type": "text/markdown"},
        {"rel": "describedby", "href": "./llms.txt", "type": "text/markdown",
         "title": "llms.txt (agent guide)"},
        {"rel": "related", "href": browser_collection(name),
         "title": "View in the Portolan browser"},
    ]
    if name in TILED:
        links.append({
            "rel": "pmtiles",
            "href": f"{PUBLIC_BASE}/{name}/{name}.pmtiles",
            "type": "application/vnd.pmtiles",
            "title": f"{name} PMTiles",
        })
    col = {
        "type": "Collection", "stac_version": "1.1.0", "stac_extensions": exts,
        "id": name, "title": f"GUR Shadow Fleet — {COLLECTIONS[name]['title']}",
        "description": COLLECTIONS[name]["desc"],
        "license": "other", "providers": PROVIDERS,
        "extent": {"spatial": {"bbox": GLOBAL_BBOX},
                   "temporal": {"interval": [[None, None]]}},
        "table:columns": cols, "table:row_count": _row_count(parquet),
        "portolan:join_keys": JOIN_KEYS,
        "assets": assets,
        "links": links,
    }
    if name in SPATIAL:
        col["table:primary_geometry"] = "geometry"
    if name in TILED:
        col["portolan:styles"] = [{"name": name, "href": f"./styles/{name}.json", "default": True}]
    return col

def build_catalog(catalog_dir, table_paths):
    catalog_dir = Path(catalog_dir)
    names = ORDER
    for name in names:
        col = _collection(name, table_paths[name], catalog_dir)
        (catalog_dir / name / "collection.json").write_text(
            json.dumps(col, ensure_ascii=False, indent=2), encoding="utf-8")
    catalog = {
        "type": "Catalog", "stac_version": "1.1.0", "id": "gur-shadow-fleet",
        "title": "GUR Shadow Fleet Catalog",
        "description": (
            CATALOG_TAGLINE + " Five linked collections — vessels, ports, visits, "
            "companies and masters — covering the ~1,400 tankers GUR tracks as moving "
            "sanctioned Russian and Iranian oil, published as GeoParquet (with PMTiles "
            "for the mappable ones) and plain Parquet. No open license is asserted; all "
            "rights remain with GUR (see RIGHTS.md)."),
        "links": [
            {"rel": "root", "href": "./catalog.json", "type": "application/json"},
            {"rel": "self", "href": f"{PUBLIC_BASE}/catalog.json",
             "type": "application/json"},
            *[{"rel": "child", "href": f"./{n}/collection.json",
               "type": "application/json", "title": n} for n in names],
            {"rel": "about", "href": "./RIGHTS.md", "type": "text/markdown",
             "title": "Provenance & rights"},
            {"rel": "describedby", "href": "./llms.txt", "type": "text/markdown",
             "title": "llms.txt (agent guide)"},
            {"rel": "related", "href": browser_catalog(),
             "title": "View in the Portolan browser"},
            {"rel": "via", "href": "https://war-sanctions.gur.gov.ua/en/transport/shadow-fleet",
             "title": "GUR source"},
        ],
    }
    (catalog_dir / "catalog.json").write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")

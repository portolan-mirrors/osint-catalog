#!/usr/bin/env python3
"""Shared build steps for the five gur-* collections.

The five collections come from one scrape of the GUR War and Sanctions
transport sections. This module runs that scrape once, derives the five
tables, and writes each one as sorted GeoParquet. A builder calls
`table(name)` and gets the path, the row count and the geometry counts.

The scrape is cached. `tools/gur/fetch.py` stores every page under
sources/gur-war-sanctions/cache/ by URL hash, so a second builder in the
same run refetches nothing. Pass GUR_REFRESH=1 to refetch every page.

Personal data: `masters` drops `dob` and `tin` here, before anything
reaches staging or the catalog (AGENTS.md "Personal data and safety").
The scrape cache under sources/ is not published.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import osintcommon as mc  # noqa: E402
from gur.derive import build_companies, build_ports, build_visits  # noqa: E402
from gur.scrape import scrape_all  # noqa: E402

SOURCE_BASE = "https://war-sanctions.gur.gov.ua/en/transport"
CACHE = mc.SOURCES / "gur-war-sanctions" / "cache"
SCRAPED = mc.SOURCES / "gur-war-sanctions" / "scraped.json"

# Fields the catalog never publishes. GUR lists them, and they identify a
# living person more precisely than a sanctions designation needs.
MASTER_DROP = ("dob", "tin")

# Columns holding a list or a dict. They are written as JSON text, because
# Parquet cannot hold a ragged nested value without a declared schema.
JSON_COLUMNS = {
    "vessels": ["former_names", "former_flags", "category", "sanctions",
                "sanctioned_by", "visited_ports", "visited_port_ids",
                "false_data", "ship_owner", "commercial_manager",
                "safety_manager", "web_links"],
    "ports": ["vessel_imos"],
    "companies": ["roles", "vessel_imos"],
    "visits": [],
    "masters": [],
}

_CACHE: dict | None = None


def scraped() -> dict:
    """The scrape result, from scraped.json when it exists, else a fresh run."""
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    refresh = os.environ.get("GUR_REFRESH") == "1"
    if SCRAPED.exists() and not refresh:
        _CACHE = json.loads(SCRAPED.read_text("utf-8"))
    else:
        CACHE.mkdir(parents=True, exist_ok=True)
        _CACHE = scrape_all(CACHE, refresh=refresh)
        SCRAPED.parent.mkdir(parents=True, exist_ok=True)
        SCRAPED.write_text(json.dumps(_CACHE, ensure_ascii=False, indent=1),
                           encoding="utf-8")
    return _CACHE


def rows(name: str) -> list[dict]:
    """The rows of one table, derived from the scrape."""
    data = scraped()
    vessels = data["vessels"]
    if name == "vessels":
        return vessels
    if name == "ports":
        return build_ports(vessels)
    if name == "visits":
        return build_visits(vessels)
    if name == "companies":
        return build_companies(vessels)
    if name == "masters":
        return [{k: v for k, v in m.items() if k not in MASTER_DROP}
                for m in data["masters"]]
    raise KeyError(name)


def _json_text(df, cols):
    """Write a list or dict column as JSON text."""
    for c in cols:
        if c in df.columns:
            df[c] = df[c].apply(
                lambda x: json.dumps(x, ensure_ascii=False)
                if isinstance(x, (list, dict)) else x)
    return df


def _geometry(name: str, rs: list[dict]):
    """The geometry column for one table, or None when the table is tabular.

    `vessels` has no position of its own. GUR publishes no coordinate for a
    vessel, so the catalog gives each vessel the MultiPoint of the ports it
    visited. A vessel with no located port gets NULL geometry, which the
    brief's data rules require instead of a dropped row.
    """
    from shapely.geometry import MultiPoint, Point
    if name == "vessels":
        out = []
        for v in rs:
            pts = [(p["lng"], p["lat"]) for p in v["visited_ports"]
                   if p.get("lat") is not None and p.get("lng") is not None]
            out.append(MultiPoint(pts) if pts else None)
        return out
    if name in ("ports", "visits"):
        return [Point(r["lng"], r["lat"])
                if r.get("lat") is not None and r.get("lng") is not None else None
                for r in rs]
    return None


def build_table(name: str, collection_id: str) -> dict:
    """Write one table as Parquet under staging and report its counts.

    A spatial table goes through `osintcommon.gpio_sort`, which Hilbert-sorts
    it, adds the bbox covering column and writes GeoParquet 2.0 with zstd.
    geopandas is never the last writer, as the brief requires. A tabular
    table has no geometry to sort, so it is written once with zstd.
    """
    import pandas as pd

    rs = rows(name)
    out_dir = mc.publish_dir(collection_id)
    out_dir.mkdir(parents=True, exist_ok=True)
    final = out_dir / f"{collection_id}.parquet"

    df = _json_text(pd.DataFrame(rs), JSON_COLUMNS[name])
    geoms = _geometry(name, rs)

    if geoms is None:
        df.to_parquet(final, index=False, compression="zstd")
        return {"path": final, "rows": len(df), "with_geometry": None, "check": None}

    import geopandas as gpd
    tmp_dir = mc.tmp_dir(collection_id)
    tmp_dir.mkdir(parents=True, exist_ok=True)
    unsorted = tmp_dir / f"{collection_id}-unsorted.parquet"
    gdf = gpd.GeoDataFrame(df, geometry=geoms, crs="OGC:CRS84")
    gdf.to_parquet(unsorted)
    check = mc.gpio_sort(unsorted, final)
    unsorted.unlink(missing_ok=True)
    return {"path": final, "rows": len(gdf),
            "with_geometry": int(gdf.geometry.notna().sum()), "check": check}

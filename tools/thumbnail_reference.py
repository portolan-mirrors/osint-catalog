#!/usr/bin/env python3
"""Render a reference collection's thumbnail from the upstream data.

    python3 tools/thumbnail_reference.py <collection-id>
    python3 tools/thumbnail_reference.py --all

A reference collection holds no data and no style, so tools/thumbnail.py
cannot draw it. This tool reads the collection's upstream data asset over
the network and draws what a reader joins to, cropped to the extent that
the collection declares.

Why not the upstream's own thumbnail. Each of the 8 upstreams publishes
one, and borrowing it is 1 line of metadata. But 6 of the 8 reference
collections declare a regional extent, mostly Ukraine, while the upstream
thumbnail shows the whole world. The borrowed image would show a reader
a global layer where this catalog points at a country. A render from the
upstream data, cropped to the declared extent, shows the real thing. It
also matches the other 9 thumbnails in this catalog, which come from
tools/thumbnail.py.

The slate hue marks these as pointers and not as data that this catalog
hosts.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import duckdb  # noqa: E402
import geopandas as gpd  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / "collections"))
import osintcommon as mc  # noqa: E402
import osint_styles as st  # noqa: E402
from thumbnail import land  # noqa: E402

MAX_FEATURES = 120_000


def upstream_href(coll: dict) -> str | None:
    for a in coll.get("assets", {}).values():
        if "data" in a.get("roles", []) and a["href"].startswith("http"):
            return a["href"]
    return None


def draw_raster(href: str, out: Path, dark: str, anchor: str, light: str) -> str:
    """Draw a COG. GHSL is the only raster upstream, and it is Mollweide.

    No reprojection happens here. The image shows the tile as it is stored.
    A thumbnail carries no graticule, so the projection does not mislead.
    """
    import numpy as np
    import rasterio
    from matplotlib.colors import LinearSegmentedColormap, PowerNorm

    with rasterio.open(href) as src:
        # Read a decimated overview, not the full grid.
        scale = max(1, max(src.width, src.height) // 1200)
        data = src.read(
            1, out_shape=(1, src.height // scale, src.width // scale))
    data = np.where(data < 0, 0, data)
    cmap = LinearSegmentedColormap.from_list("ref", ["#f7f7f7", light, anchor, dark])
    fig = plt.figure(figsize=(6, 4), dpi=150, facecolor="#dfe6ec")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor("#dfe6ec")
    # Population is heavy-tailed, so a linear ramp shows almost nothing.
    ax.imshow(data, cmap=cmap, norm=PowerNorm(gamma=0.3, vmin=0,
                                              vmax=max(1, float(data.max()))),
              aspect="auto")
    ax.set_axis_off()
    fig.savefig(out, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    return f"raster {data.shape[1]}x{data.shape[0]}"


def draw_vector(href: str, bbox: list, out: Path,
                dark: str, anchor: str, light: str) -> str:
    minx, miny, maxx, maxy = bbox
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial;")
    con.execute("SET memory_limit='4GB'")
    env = f"ST_MakeEnvelope({minx}, {miny}, {maxx}, {maxy})"
    n = con.execute(
        f"SELECT count(*) FROM read_parquet('{href}') "
        f"WHERE geometry IS NOT NULL AND ST_Intersects(geometry, {env})"
    ).fetchone()[0]
    # Cap the draw. A part file of Overture divisions holds far more
    # geometry than a 900x600 image can show.
    limit = f"USING SAMPLE {MAX_FEATURES} ROWS" if n > MAX_FEATURES else ""
    gdf = con.execute(
        f"SELECT ST_AsWKB(geometry) AS wkb FROM read_parquet('{href}') "
        f"WHERE geometry IS NOT NULL AND ST_Intersects(geometry, {env}) {limit}"
    ).df()
    con.close()
    if gdf.empty:
        raise SystemExit(f"no geometry inside {bbox}")
    from shapely import from_wkb
    # DuckDB returns a bytearray. shapely wants bytes.
    g = gpd.GeoDataFrame(
        geometry=from_wkb([bytes(b) for b in gdf["wkb"]]), crs="OGC:CRS84")

    fig = plt.figure(figsize=(6, 4), dpi=150, facecolor="#dfe6ec")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor("#dfe6ec")
    land().plot(ax=ax, color="#f6f4ef", edgecolor="#c9c4b8", linewidth=0.2)
    gt = g.geometry.geom_type.iloc[0]
    if "Polygon" in gt:
        g.plot(ax=ax, color=light, edgecolor=anchor, linewidth=0.3, alpha=0.85)
    elif "Line" in gt:
        g.plot(ax=ax, color=anchor, linewidth=0.5)
    else:
        g.plot(ax=ax, color=anchor, markersize=1.2, linewidth=0,
               alpha=0.8)
    padx = max((maxx - minx) * 0.12, 0.4)
    pady = max((maxy - miny) * 0.12, 0.4)
    minx, miny, maxx, maxy = minx - padx, miny - pady, maxx + padx, maxy + pady
    w, h = maxx - minx, maxy - miny
    if w / h > 1.5:
        cy = (miny + maxy) / 2
        miny, maxy = cy - w / 3, cy + w / 3
    else:
        cx = (minx + maxx) / 2
        minx, maxx = cx - h * 0.75, cx + h * 0.75
    ax.set_xlim(minx, maxx)
    ax.set_ylim(miny, maxy)
    ax.set_axis_off()
    fig.savefig(out, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    return f"{len(g):,} of {n:,} features"


def one(cid: str) -> None:
    cpath = cid if "/" in cid else mc.coll_path(cid)
    coll = json.loads((mc.CATALOG / cpath / "collection.json").read_text())
    href = upstream_href(coll)
    if not href:
        raise SystemExit(f"{cpath}: no upstream data asset")
    bbox = coll["extent"]["spatial"]["bbox"][0]
    dark, anchor, light = st.GROUP_HUES["reference"]
    out = mc.CATALOG / cpath / "thumbnail.png"
    if href.lower().endswith((".tif", ".tiff")):
        what = draw_raster(href, out, dark, anchor, light)
    else:
        what = draw_vector(href, bbox, out, dark, anchor, light)
    print(f"wrote {out} ({out.stat().st_size // 1024} KB) from {what}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("collection", nargs="?")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()
    if args.all:
        for f in sorted((mc.CATALOG / "reference").glob("*/collection.json")):
            cid = json.loads(f.read_text())["id"]
            try:
                one(cid)
            except Exception as e:
                print(f"FAILED {cid}: {type(e).__name__} {str(e)[:110]}")
    elif args.collection:
        one(args.collection)
    else:
        ap.error("give a collection id or --all")
    return 0


if __name__ == "__main__":
    sys.exit(main())

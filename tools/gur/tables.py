import json
import subprocess
from pathlib import Path
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point, MultiPoint
from .derive import build_ports, build_visits, build_companies

def _json_cols(df, cols):
    for c in cols:
        if c in df.columns:
            df[c] = df[c].apply(lambda x: json.dumps(x, ensure_ascii=False)
                                if isinstance(x, (list, dict)) else x)
    return df

def finalize_geoparquet(path):
    """Upgrade GeoParquet 1.1 (geopandas) -> 2.0 via gpio; non-fatal if gpio absent."""
    tmp = str(path) + ".tmp.parquet"
    try:
        subprocess.run(["gpio", "convert", "geoparquet", str(path), tmp,
                        "--geoparquet-version", "2.0", "--compression-level", "15"],
                       check=True, capture_output=True)
        Path(tmp).replace(path)
    except (FileNotFoundError, subprocess.CalledProcessError):
        Path(tmp).unlink(missing_ok=True)

def _write_geo(rows, geoms, path, json_cols=()):
    path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows)
    df = _json_cols(df, json_cols)
    gdf = gpd.GeoDataFrame(df, geometry=geoms, crs="EPSG:4326")
    gdf.to_parquet(path)
    finalize_geoparquet(path)

def _write_plain(rows, path, json_cols=()):
    path.parent.mkdir(parents=True, exist_ok=True)
    df = _json_cols(pd.DataFrame(rows), json_cols)
    df.to_parquet(path, index=False)

def write_tables(data, outdir) -> dict:
    outdir = Path(outdir)
    vessels = data["vessels"]
    ports = build_ports(vessels)
    visits = build_visits(vessels)
    companies = build_companies(vessels)

    paths = {}

    # vessels: MultiPoint of visited ports (None -> empty)
    vgeom = []
    for v in vessels:
        pts = [(p["lng"], p["lat"]) for p in v["visited_ports"]
               if p.get("lat") is not None]
        vgeom.append(MultiPoint(pts) if pts else None)
    paths["vessels"] = outdir / "vessels" / "vessels.parquet"
    _write_geo(vessels, vgeom, paths["vessels"],
               json_cols=["former_names", "former_flags", "category", "sanctions",
                          "sanctioned_by", "visited_ports", "visited_port_ids",
                          "false_data", "ship_owner", "commercial_manager",
                          "safety_manager", "web_links"])

    paths["ports"] = outdir / "ports" / "ports.parquet"
    _write_geo(ports, [Point(p["lng"], p["lat"]) for p in ports], paths["ports"],
               json_cols=["vessel_imos"])

    paths["visits"] = outdir / "visits" / "visits.parquet"
    _write_geo(visits, [Point(p["lng"], p["lat"]) for p in visits], paths["visits"])

    paths["companies"] = outdir / "companies" / "companies.parquet"
    _write_plain(companies, paths["companies"], json_cols=["roles", "vessel_imos"])

    paths["masters"] = outdir / "masters" / "masters.parquet"
    _write_plain(data["masters"], paths["masters"])
    return paths

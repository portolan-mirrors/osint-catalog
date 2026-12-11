import json
import shutil
import subprocess
from pathlib import Path
import duckdb

BASE = "https://data.source.coop/cholmes/gur-shadow-fleet"


def geojsonseq_from_parquet(parquet, out):
    out = Path(out)
    con = duckdb.connect()
    con.execute("INSTALL spatial;")
    con.execute("LOAD spatial;")
    con.execute(f"""COPY (SELECT * FROM read_parquet('{str(parquet)}'))
                    TO '{str(out)}' (FORMAT GDAL, DRIVER 'GeoJSONSeq');""")
    return out


def build_pmtiles(parquet, out_pmtiles, layer):
    out_pmtiles = Path(out_pmtiles)
    out_pmtiles.unlink(missing_ok=True)
    if shutil.which("gpio"):
        subprocess.run(["gpio", "pmtiles", "create", str(parquet), str(out_pmtiles),
                        "--layer", layer, "--min-zoom", "0", "--max-zoom", "10"],
                       check=True)
        return out_pmtiles
    seq = geojsonseq_from_parquet(parquet, out_pmtiles.with_suffix(".geojsonseq"))
    subprocess.run(["tippecanoe", "-fo", str(out_pmtiles), "-l", layer,
                    "-Z", "0", "-z", "10", "-r1",
                    "--no-feature-limit", "--no-tile-size-limit", str(seq)], check=True)
    return out_pmtiles


def write_style(name, out_json):
    out_json = Path(out_json)
    color = ["case", ["==", ["get", "is_russian"], True], "#e23", "#28d"]
    radius = ["interpolate", ["linear"], ["coalesce", ["get", "vessel_count"], 1],
              1, 3, 50, 12]
    style = {
        "version": 8,
        "sources": {name: {"type": "vector",
                           "url": f"pmtiles://{BASE}/{name}/{name}.pmtiles"}},
        "layers": [{
            "id": f"{name}-circles", "type": "circle", "source": name,
            "source-layer": name,
            "paint": {"circle-color": color, "circle-radius": radius,
                      "circle-stroke-width": 0.5, "circle-stroke-color": "#000"}}],
    }
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(style, indent=2), encoding="utf-8")
    return out_json

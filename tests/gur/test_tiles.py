import json, shutil
import pytest
from pathlib import Path
from gur.tiles import write_style, build_pmtiles
from gur.parse_vessel import parse_vessel
from gur.tables import write_tables

def test_style(tmp_path):
    p = write_style("ports", tmp_path / "ports.json")
    style = json.loads(p.read_text())
    assert style["version"] == 8
    assert any(l["type"] == "circle" for l in style["layers"])

@pytest.mark.skipif(not shutil.which("gpio") and not shutil.which("tippecanoe"),
                    reason="needs gpio or tippecanoe")
def test_pmtiles(fixtures, tmp_path):
    vs = [parse_vessel((fixtures / "vessel_starlight_1547.html").read_text("utf-8"), "1547")]
    vs[0]["shadow_fleet"] = True
    paths = write_tables({"vessels": vs, "masters": []}, tmp_path)
    out = build_pmtiles(paths["ports"], tmp_path / "ports.pmtiles", "ports")
    assert out.exists() and out.stat().st_size > 0

@pytest.mark.skipif(not shutil.which("gpio") and not shutil.which("tippecanoe"),
                    reason="needs gpio or tippecanoe")
def test_pmtiles_idempotent(fixtures, tmp_path):
    """build_pmtiles must succeed on a second call to the same output path."""
    vs = [parse_vessel((fixtures / "vessel_starlight_1547.html").read_text("utf-8"), "1547")]
    vs[0]["shadow_fleet"] = True
    paths = write_tables({"vessels": vs, "masters": []}, tmp_path)
    out_path = tmp_path / "ports.pmtiles"
    build_pmtiles(paths["ports"], out_path, "ports")
    # Second call — would raise CalledProcessError (exit 104) before the fix
    out = build_pmtiles(paths["ports"], out_path, "ports")
    assert out.exists() and out.stat().st_size > 0

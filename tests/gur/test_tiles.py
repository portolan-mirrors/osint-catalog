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

# Both paths in tools/gur/tiles.py build_pmtiles() need tippecanoe. `gpio
# pmtiles` runs tippecanoe itself and reports "tippecanoe not found in PATH"
# without it, and the fallback runs tippecanoe directly. gpio alone is not
# enough, and this test failed that way in run 52755552822.
@pytest.mark.skipif(not shutil.which("tippecanoe"), reason="needs tippecanoe")
def test_pmtiles(fixtures, tmp_path):
    vs = [parse_vessel((fixtures / "vessel_starlight_1547.html").read_text("utf-8"), "1547")]
    vs[0]["shadow_fleet"] = True
    paths = write_tables({"vessels": vs, "masters": []}, tmp_path)
    out = build_pmtiles(paths["ports"], tmp_path / "ports.pmtiles", "ports")
    assert out.exists() and out.stat().st_size > 0

# Both paths in tools/gur/tiles.py build_pmtiles() need tippecanoe. `gpio
# pmtiles` runs tippecanoe itself and reports "tippecanoe not found in PATH"
# without it, and the fallback runs tippecanoe directly. gpio alone is not
# enough, and this test failed that way in run 52755552822.
@pytest.mark.skipif(not shutil.which("tippecanoe"), reason="needs tippecanoe")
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

import json
from pathlib import Path
from gur.parse_vessel import parse_vessel
from gur.tables import write_tables
from gur.stac import build_catalog

def test_catalog_structure(fixtures, tmp_path):
    vs = [parse_vessel((fixtures / "vessel_starlight_1547.html").read_text("utf-8"), "1547")]
    vs[0]["shadow_fleet"] = True
    paths = write_tables({"vessels": vs, "masters": []}, tmp_path)
    build_catalog(tmp_path, paths)
    cat = json.loads((tmp_path / "catalog.json").read_text())
    assert cat["type"] == "Catalog" and cat["stac_version"] == "1.1.0"
    child_hrefs = [l["href"] for l in cat["links"] if l["rel"] == "child"]
    assert any("vessels/collection.json" in h for h in child_hrefs)
    col = json.loads((tmp_path / "ports" / "collection.json").read_text())
    assert col["license"] == "other"
    assert col["extent"]["spatial"]["bbox"] == [[-180, -90, 180, 90]]
    assert any(a.get("type") == "application/vnd.apache.parquet"
               or a.get("href", "").endswith(".parquet")
               for a in col["assets"].values())


def test_ports_tiled_metadata(fixtures, tmp_path):
    vs = [parse_vessel((fixtures / "vessel_starlight_1547.html").read_text("utf-8"), "1547")]
    vs[0]["shadow_fleet"] = True
    paths = write_tables({"vessels": vs, "masters": []}, tmp_path)
    build_catalog(tmp_path, paths)
    col = json.loads((tmp_path / "ports" / "collection.json").read_text())

    # portolan:styles present and first entry has default=True
    assert "portolan:styles" in col
    assert col["portolan:styles"][0]["default"] is True

    # pmtiles link present pointing to https://data.source.coop and ending in ports.pmtiles
    pmtiles_links = [l for l in col["links"] if l.get("rel") == "pmtiles"]
    assert pmtiles_links, "Expected a pmtiles link in ports collection"
    href = pmtiles_links[0]["href"]
    assert "https://data.source.coop" in href
    assert href.endswith("ports.pmtiles")

    # web-map-links extension URL in stac_extensions
    assert "https://stac-extensions.github.io/web-map-links/v1.3.0/schema.json" in col["stac_extensions"]

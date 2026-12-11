import json
from pathlib import Path
import pytest

CATALOG = Path(__file__).parents[1] / "catalog"

@pytest.mark.skipif(not (CATALOG / "catalog.json").exists(),
                    reason="catalog not built yet")
def test_relative_links_resolve():
    for jf in CATALOG.rglob("*.json"):
        doc = json.loads(jf.read_text())
        for link in doc.get("links", []):
            href = link["href"]
            if href.startswith("http") or href.startswith("pmtiles"):
                continue
            assert (jf.parent / href).resolve().exists(), f"{jf}: {href}"

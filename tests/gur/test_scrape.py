from pathlib import Path
from gur.scrape import scrape_all

def test_scrape_with_fake_fetcher(fixtures, tmp_path):
    pages = {
        "ships?page=1": (fixtures / "ships_listing_p1.html").read_text(encoding="utf-8"),
        "shadow-fleet?page=1": (fixtures / "shadowfleet_listing_p1.html").read_text(encoding="utf-8"),
        "captains?page=1": (fixtures / "captains_listing_p1.html").read_text(encoding="utf-8"),
    }
    detail = (fixtures / "vessel_starlight_1547.html").read_text(encoding="utf-8")

    def fake(url, cache_dir, **kw):
        for key, html in pages.items():
            if key in url:
                return html
        return detail  # any /ships/{id}

    data = scrape_all(tmp_path, limit=3, fetcher=fake)
    assert len(data["vessels"]) == 3
    assert "imo" in data["vessels"][0]
    assert isinstance(data["vessels"][0]["shadow_fleet"], bool)
    assert len(data["masters"]) >= 10

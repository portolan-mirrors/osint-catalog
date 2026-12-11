from gur.parse_listing import ship_ids, last_page, shadow_fleet_ids
from gur.parse_masters import parse_masters

def test_ship_ids(fixtures):
    ids = ship_ids((fixtures / "ships_listing_p1.html").read_text(encoding="utf-8"))
    assert len(ids) == 12 and all(i.isdigit() for i in ids)

def test_last_page(fixtures):
    html = (fixtures / "ships_listing_p1.html").read_text(encoding="utf-8")
    assert last_page(html, "ships") >= 100

def test_shadow_fleet_ids(fixtures):
    ids = shadow_fleet_ids((fixtures / "shadowfleet_listing_p1.html").read_text(encoding="utf-8"))
    assert len(ids) == 12

def test_masters(fixtures):
    ms = parse_masters((fixtures / "captains_listing_p1.html").read_text(encoding="utf-8"))
    assert len(ms) >= 10
    m = ms[0]
    assert m["name"] and m["vessel_gur_id"].isdigit()
    assert "citizenship" in m

def test_masters_vessel_name(fixtures):
    ms = parse_masters((fixtures / "captains_listing_p1.html").read_text(encoding="utf-8"))
    m = ms[0]
    assert m["name"] == "GRINIK Igor", f"expected 'GRINIK Igor', got {m['name']!r}"
    assert m["vessel_name"] == "FEDOR", f"expected 'FEDOR', got {m['vessel_name']!r}"

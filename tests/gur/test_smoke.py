def test_fixtures_present(fixtures):
    assert (fixtures / "vessel_starlight_1547.html").exists()
    assert (fixtures / "ships_listing_p1.html").exists()

from gur.parse_vessel import parse_vessel


def load(fixtures, name):
    return (fixtures / name).read_text(encoding="utf-8")


def test_scalars(fixtures):
    v = parse_vessel(load(fixtures, "vessel_starlight_1547.html"), "1547")
    assert v["imo"] == "9275995"
    assert v["name"] == "STARLIGHT"
    assert v["dwt"] == 47994
    assert v["vessel_type"] == "Oil Products Tanker"
    assert v["ais_shutdown"] is True
    assert v["calling_at_russian_ports"] is True


def test_false_data_deduped(fixtures):
    v = parse_vessel(load(fixtures, "vessel_starlight_1547.html"), "1547")
    assert len(v["false_data"]) == 1
    fd = v["false_data"][0]
    assert fd["flag"] == "Curaçao"
    assert fd["mmsi"] == "306112000"
    assert fd["call_sign"] == "8PJB6"


def test_visited_ports_with_geo(fixtures):
    v = parse_vessel(load(fixtures, "vessel_starlight_1547.html"), "1547")
    nak = next(p for p in v["visited_ports"] if p["name"] == "Nakhodka")
    assert nak["country"].lower() == "russia"
    assert nak["is_russian"] is True
    assert isinstance(nak["port_id"], int)


def test_corporate(fixtures):
    v = parse_vessel(load(fixtures, "vessel_starlight_1547.html"), "1547")
    assert v["sanctioned_by"] == ["USA", "Ukraine"]


def test_paros_fixture(fixtures):
    v = parse_vessel(load(fixtures, "vessel_paros_1571.html"), "1571")
    assert v["imo"] == "9296195"
    assert v["p_and_i_club"] == "The London P&I Club"
    assert any(p["name"] == "Primorsk" for p in v["visited_ports"])


def test_main_vessel_mmsi_call_sign_blank(fixtures):
    """STARLIGHT's real MMSI/Call sign are blank — guard must return None, not a label."""
    v = parse_vessel(load(fixtures, "vessel_starlight_1547.html"), "1547")
    assert v["mmsi"] is None
    assert v["call_sign"] is None


def test_false_data_call_sign_captured():
    """Regression: false_data window must be wide enough to capture Call sign value.
    A full block is: Vessel name | <name> | Flag | <flag> | MMSI | <mmsi> | Call sign | <value>
    — that is 8 items after the trigger line, so the slice must be [i+1:i+9]."""
    html = """
    <html><body>
    <div>IMO</div><div>1234567</div>
    <div>Flag (Current)</div><div>Panama</div>
    <div>False data used by the vessel</div>
    <div>Vessel name</div><div>ATLANTIC</div>
    <div>Flag</div><div>Panama</div>
    <div>MMSI</div><div>352000111</div>
    <div>Call sign</div><div>3XYZ9</div>
    </body></html>
    """
    v = parse_vessel(html, "9999")
    assert len(v["false_data"]) >= 1
    fd = v["false_data"][0]
    assert fd["vessel_name"] == "ATLANTIC"
    assert fd["call_sign"] == "3XYZ9"


def test_former_names_split_on_slash(fixtures):
    """Regression: former_names on GUR are joined by " / " on a single line.
    Must split on "/" and strip whitespace, with no "/" in result."""
    v = parse_vessel(load(fixtures, "vessel_starlight_1547.html"), "1547")
    assert len(v["former_names"]) > 1
    assert all("/" not in name for name in v["former_names"])
    assert "Northern Dawn" in v["former_names"]
    # Verify former_flags unchanged (already correct)
    assert v["former_flags"] == ["Panama", "Marshall Islands", "Hong Kong"]


def test_sanctioned_flags(fixtures):
    """Test sanctioned_* boolean flags derived from sanctioned_by list."""
    v = parse_vessel(load(fixtures, "vessel_starlight_1547.html"), "1547")
    assert v["sanctioned_us"] is True
    assert v["sanctioned_ua"] is True
    assert v["sanctioned_eu"] is False
    assert v["sanctioned_uk"] is False
    assert v["sanctioned_ch"] is False
    assert v["sanctioned_ca"] is False
    assert isinstance(v["scrape_date"], str) and v["scrape_date"]


from gur.extract import text_lines, value_after, collect_between, geodata_ports

def test_geodata_ports(fixtures):
    html = (fixtures / "vessel_starlight_1547.html").read_text(encoding="utf-8")
    ports = geodata_ports(html)
    names = {p["name"] for p in ports}
    assert "Nakhodka" in names
    nak = next(p for p in ports if p["name"] == "Nakhodka")
    assert isinstance(nak["port_id"], int)
    assert -90 <= nak["lat"] <= 90 and -180 <= nak["lng"] <= 180

def test_value_after_and_lines(fixtures):
    html = (fixtures / "vessel_starlight_1547.html").read_text(encoding="utf-8")
    lines = text_lines(html)
    assert value_after(lines, "DWT") == "47994"
    assert value_after(lines, "Cases of AIS shutdown") == "Yes"

def test_collect_between(fixtures):
    html = (fixtures / "vessel_starlight_1547.html").read_text(encoding="utf-8")
    lines = text_lines(html)
    auth = collect_between(lines, "Sanctions", ("Sanctions lifted",))
    assert "USA" in auth and "Ukraine" in auth

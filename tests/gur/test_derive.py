from gur.parse_vessel import parse_vessel
from gur.derive import build_ports, build_visits, build_companies

def vlist(fixtures):
    return [parse_vessel((fixtures / f).read_text(encoding="utf-8"), gid)
            for f, gid in [("vessel_starlight_1547.html", "1547"),
                           ("vessel_paros_1571.html", "1571")]]

def test_ports_unique_and_russian(fixtures):
    ports = build_ports(vlist(fixtures))
    ids = [p["port_id"] for p in ports]
    assert len(ids) == len(set(ids))
    assert any(p["is_russian"] for p in ports)

def test_visits_explode(fixtures):
    vs = vlist(fixtures)
    visits = build_visits(vs)
    assert len(visits) == sum(len(v["visited_ports"]) for v in vs)
    assert all(set(["imo", "port_id", "lat"]) <= set(x) for x in visits)

def test_companies(fixtures):
    comps = build_companies(vlist(fixtures))
    assert all(c["company_imo"] for c in comps)
    assert all("owner" in c["roles"] or "commercial_manager" in c["roles"]
               or "safety_manager" in c["roles"] for c in comps)

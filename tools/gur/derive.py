def build_ports(vessels):
    by_id = {}
    for v in vessels:
        for p in v["visited_ports"]:
            if not p.get("port_id"):
                continue
            rec = by_id.setdefault(p["port_id"], {
                "port_id": p["port_id"], "name": p["name"], "country": p["country"],
                "is_russian": p["is_russian"], "lat": p["lat"], "lng": p["lng"],
                "vessel_count": 0, "vessel_imos": []})
            if v["imo"] and v["imo"] not in rec["vessel_imos"]:
                rec["vessel_imos"].append(v["imo"])
                rec["vessel_count"] += 1
    return list(by_id.values())

def build_visits(vessels):
    out = []
    for v in vessels:
        for p in v["visited_ports"]:
            if not p.get("port_id"):
                continue
            out.append({"imo": v["imo"], "vessel_gur_id": v["gur_id"],
                        "vessel_name": v["name"], "port_id": p["port_id"],
                        "port_name": p["name"], "port_country": p["country"],
                        "is_russian": p["is_russian"], "lat": p["lat"], "lng": p["lng"]})
    return out

def build_companies(vessels):
    by_imo = {}
    roles = {"ship_owner": "owner", "commercial_manager": "commercial_manager",
             "safety_manager": "safety_manager"}
    for v in vessels:
        for field, role in roles.items():
            c = v.get(field)
            if not c or not c.get("company_imo"):
                continue
            rec = by_imo.setdefault(c["company_imo"], {
                "company_imo": c["company_imo"], "name": c["name"],
                "country": c["country"], "roles": [],
                "vessel_count": 0, "vessel_imos": []})
            if role not in rec["roles"]:
                rec["roles"].append(role)
            if v["imo"] and v["imo"] not in rec["vessel_imos"]:
                rec["vessel_imos"].append(v["imo"])
                rec["vessel_count"] += 1
    return list(by_imo.values())

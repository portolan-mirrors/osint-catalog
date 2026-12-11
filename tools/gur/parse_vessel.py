import datetime
import re
from .extract import (text_lines, value_after, collect_between,
                      geodata_ports, external_links)

_INT = lambda s: int(re.sub(r"[^\d]", "", s)) if s and re.search(r"\d", s) else None
_FLOAT = lambda s: float(re.sub(r"[^\d.]", "", s)) if s and re.search(r"\d", s) else None

# Labels that follow blank fields — if value_after returns one of these, the field is blank
_BLANK_GUARDS = {
    "mmsi": {"Call sign", "Vessel Type", "Flag (Current)", "P&I Club"},
    "call_sign": {"Vessel Type", "Flag (Current)", "P&I Club", "MMSI"},
    "flag_current": {"MMSI", "Call sign"},
    "p_and_i_club": {"Sanctions", ""},
}


def _value_after_from(lines, label, start_idx):
    """Like value_after but starts searching from start_idx."""
    for i in range(start_idx, len(lines) - 1):
        if lines[i] == label:
            return lines[i + 1]
    return None


def _main_vessel_section_start(lines):
    """Return the index of the main vessel's 'Flag (Current)' label.
    The main vessel field section always has: IMO → Flag (Current) → MMSI → Call sign.
    We find the 'Flag (Current)' label, which only appears in the main section."""
    for i, ln in enumerate(lines):
        if ln == "Flag (Current)":
            return i
    return 0

_CORP_LABELS = {
    "ship_owner": "Ship Owner (IMO / Country / Date)",
    "commercial_manager": "Commercial ship manager (IMO / Country / Date)",
    "safety_manager": "Ship Safety Management Manager (IMO / Country / Date)",
}
_CORP_RE = re.compile(r"^(.*?)\s*\(\s*([0-9]+)\s*/\s*(.+?)\s*/\s*([0-9.]+)\s*\)\s*$")

# Labels that look like form labels — used to detect blank "Vessel name" entries
_KNOWN_LABELS = {
    "Flag", "MMSI", "Call sign", "Vessel Type", "Category", "IMO",
    "Flag (Current)", "Sanctions", "P&I Club", "Sanctions lifted",
    "Build year", "Builder (country)", "Former ship names", "Flags (former)",
}


def _vessel_name(lines):
    """Return the first 'Vessel name' value that is not itself a label."""
    for i, ln in enumerate(lines):
        if ln == "Vessel name" and i + 1 < len(lines):
            nxt = lines[i + 1]
            if nxt not in _KNOWN_LABELS:
                return nxt
    return None


def _corporate(lines, label):
    val = value_after(lines, label)
    if not val:
        return None
    m = _CORP_RE.match(val)
    if not m:
        return {"name": val, "company_imo": None, "country": None, "date": None}
    return {"name": m.group(1), "company_imo": m.group(2),
            "country": m.group(3), "date": m.group(4)}


def _false_data(lines):
    """Each block: 'False data used by the vessel' then Vessel name/Flag/MMSI/Call sign.
    Limit segment to 7 lines to avoid bleeding into the next section."""
    blocks = []
    for i, ln in enumerate(lines):
        if ln != "False data used by the vessel":
            continue
        # 4 labels + up to 4 values = 8 lines max
        seg = lines[i + 1:i + 9]

        def after(lbl):
            for j, s in enumerate(seg):
                if s == lbl and j + 1 < len(seg) and seg[j + 1] not in (
                        "Vessel name", "Flag", "MMSI", "Call sign"):
                    return seg[j + 1]
            return None

        blocks.append({"vessel_name": after("Vessel name"), "flag": after("Flag"),
                       "mmsi": after("MMSI"), "call_sign": after("Call sign")})
    # dedup: use (flag, mmsi, call_sign) as key — vessel_name may differ across renders
    out, seen = [], set()
    for b in blocks:
        key = (b["flag"], b["mmsi"], b["call_sign"])
        if key not in seen and any(b.values()):
            seen.add(key)
            out.append(b)
    return out


def _visited_ports(html, lines):
    geo = {p["name"]: p for p in geodata_ports(html)}
    # text region: between "Visited ports" and the map hint
    region = collect_between(lines, "Visited ports",
                             ("Use Ctrl+scroll to zoom", "Available additional information"),
                             skip=(",",))
    text = " ".join(region)
    out, seen = [], set()
    for m in re.finditer(r"([^,(]+?)\s*\(([^)]+)\)", text):
        name = m.group(1).strip().lstrip(",").strip()
        country = m.group(2).strip()
        if not name or name in seen:
            continue
        seen.add(name)
        g = geo.get(name)
        out.append({"port_id": g["port_id"] if g else None,
                    "name": name, "country": country,
                    "lat": g["lat"] if g else None, "lng": g["lng"] if g else None,
                    "is_russian": country.lower() == "russia"})
    return out


def _photo(html):
    m = re.search(r'src=[\'"]([^\'"]*uploads/Ships/[^\'"]+)[\'"]', html)
    if not m:
        return None
    src = m.group(1)
    return src if src.startswith("http") else "https://war-sanctions.gur.gov.ua" + src


def _description(lines):
    region = collect_between(lines, "Vessel information",
                             ("Cases of AIS shutdown", "Available additional information"),
                             skip=())
    return " ".join(region).strip() or None


def _sanctioned_flags(sanctioned_by):
    """Convert sanctioned_by list to boolean flags for each authority."""
    entries = sanctioned_by or []

    def has_authority(auth_name):
        auth_lower = auth_name.lower()
        for entry in entries:
            entry_lower = entry.lower()
            # Exact match or as a separate word
            if auth_lower == entry_lower:
                return True
            # Check as a separate word (e.g., "usa" in "usa and others" but not "usaland")
            if f" {auth_lower} " in f" {entry_lower} ":
                return True
        return False

    return {
        "sanctioned_eu": has_authority("EU"),
        "sanctioned_us": has_authority("USA"),
        "sanctioned_uk": has_authority("UK"),
        "sanctioned_ua": has_authority("Ukraine"),
        "sanctioned_ch": has_authority("Switzerland"),
        "sanctioned_ca": has_authority("Canada"),
    }


def parse_vessel(html: str, gur_id: str) -> dict:
    lines = text_lines(html)
    sanctioned_by = collect_between(lines, "Sanctions", ("Sanctions lifted",))
    visited = _visited_ports(html, lines)

    flag_current_idx = _main_vessel_section_start(lines)
    mmsi = _value_after_from(lines, "MMSI", flag_current_idx)
    if mmsi in _BLANK_GUARDS["mmsi"]:
        mmsi = None

    call_sign = _value_after_from(lines, "Call sign", flag_current_idx)
    if call_sign in _BLANK_GUARDS["call_sign"]:
        call_sign = None

    flag_current = value_after(lines, "Flag (Current)")
    if flag_current in _BLANK_GUARDS["flag_current"]:
        flag_current = None

    p_and_i_club = value_after(lines, "P&I Club")
    if p_and_i_club in _BLANK_GUARDS["p_and_i_club"] or not p_and_i_club:
        p_and_i_club = None

    sanctioned_flags = _sanctioned_flags(sanctioned_by)

    rec = {
        "imo": value_after(lines, "IMO"),
        "gur_id": str(gur_id),
        "name": _vessel_name(lines),
        "updated_date": value_after(lines, "Updated:"),
        "flag_current": flag_current,
        "mmsi": mmsi,
        "call_sign": call_sign,
        "vessel_type": value_after(lines, "Vessel Type"),
        "length_m": _FLOAT(value_after(lines, "Length (m)")),
        "gross_tonnage": _INT(value_after(lines, "Gross tonnage")),
        "dwt": _INT(value_after(lines, "DWT")),
        "build_year": _INT(value_after(lines, "Build year")),
        "builder": value_after(lines, "Builder (country)"),
        "builder_country": None,
        "former_names": [
            part.strip() for item in collect_between(
                lines, "Former ship names", ("Flags (former)", "Build year"), skip=("/",))
            for part in item.split("/") if part.strip()
        ],
        "former_flags": [x for x in collect_between(
            lines, "Flags (former)", ("Build year", "Builder (country)"), skip=("/",))],
        "category": collect_between(lines, "Category", ("IMO",)),
        "p_and_i_club": p_and_i_club,
        "sanctioned_by": sanctioned_by,
        "sanctions": [{"authority": a} for a in sanctioned_by],
        "sanctions_lifted": value_after(lines, "Sanctions lifted"),
        "ais_shutdown": value_after(lines, "Cases of AIS shutdown") == "Yes",
        "calling_at_russian_ports": value_after(lines, "Calling at russian ports") == "Yes",
        "visited_ports": visited,
        "visited_port_ids": [p["port_id"] for p in visited if p["port_id"]],
        "false_data": _false_data(lines),
        "ship_owner": _corporate(lines, _CORP_LABELS["ship_owner"]),
        "commercial_manager": _corporate(lines, _CORP_LABELS["commercial_manager"]),
        "safety_manager": _corporate(lines, _CORP_LABELS["safety_manager"]),
        "description": _description(lines),
        "web_links": external_links(html),
        "photo_url": _photo(html),
        "source_url": f"https://war-sanctions.gur.gov.ua/en/transport/ships/{gur_id}",
        "scrape_date": datetime.date.today().isoformat(),
        "sanctioned_eu": sanctioned_flags["sanctioned_eu"],
        "sanctioned_us": sanctioned_flags["sanctioned_us"],
        "sanctioned_uk": sanctioned_flags["sanctioned_uk"],
        "sanctioned_ua": sanctioned_flags["sanctioned_ua"],
        "sanctioned_ch": sanctioned_flags["sanctioned_ch"],
        "sanctioned_ca": sanctioned_flags["sanctioned_ca"],
    }
    return rec

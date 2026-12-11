import re
from .extract import text_lines


def parse_masters(html: str) -> list[dict]:
    """Cards repeat: Name / Date and place of birth / TIN / Citizenship /
    'Master of the vessel X' with a /ships/{id} link nearby."""
    soup_lines = text_lines(html)
    # Split into card chunks on the "Name" label.
    idxs = [i for i, l in enumerate(soup_lines) if l == "Name"]
    ship_links = re.findall(r"/transport/ships/(\d+)", html)
    out = []
    for k, i in enumerate(idxs):
        chunk = soup_lines[i:idxs[k + 1]] if k + 1 < len(idxs) else soup_lines[i:i + 12]

        def v(label, chunk=chunk):
            for j, s in enumerate(chunk):
                if s == label and j + 1 < len(chunk):
                    return chunk[j + 1]
            return None

        vessel_name = None
        known_labels = {
            "Name", "Date and place of birth", "TIN", "Citizenship",
            "Master of the vessel", "Category of the vessel",
        }
        for j, s in enumerate(chunk):
            if s == "Master of the vessel" and j + 1 < len(chunk):
                candidate = chunk[j + 1]
                if candidate not in known_labels:
                    vessel_name = candidate
        out.append({
            "name": v("Name"),
            "dob": v("Date and place of birth"),
            "tin": v("TIN"),
            "citizenship": v("Citizenship"),
            "vessel_name": vessel_name,
            "vessel_gur_id": ship_links[k] if k < len(ship_links) else None,
            "source_url": "https://war-sanctions.gur.gov.ua/en/transport/captains",
        })
    return out

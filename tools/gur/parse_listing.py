import re


def _ids(html, section):
    pat = rf"/transport/{section}/(\d+)"
    out, seen = [], set()
    for m in re.finditer(pat, html):
        if m.group(1) not in seen:
            seen.add(m.group(1))
            out.append(m.group(1))
    return out


def ship_ids(html):
    return _ids(html, "ships")


def shadow_fleet_ids(html):
    return _ids(html, "shadow-fleet")


def last_page(html, section):
    nums = [int(x) for x in re.findall(rf"{section}\?page=(\d+)", html)]
    return max(nums) if nums else 1

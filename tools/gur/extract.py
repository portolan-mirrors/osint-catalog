import re
import json
from bs4 import BeautifulSoup


def text_lines(html: str) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    for t in soup(["script", "style"]):
        t.decompose()
    raw = soup.get_text("\n")
    out = []
    for ln in raw.split("\n"):
        s = re.sub(r"\s+", " ", ln).strip()
        if s:
            out.append(s)
    return out


def value_after(lines, label):
    for i, ln in enumerate(lines):
        if ln == label and i + 1 < len(lines):
            return lines[i + 1]
    return None


def collect_between(lines, start, stops, skip=(",", "/")):
    out, capturing = [], False
    stops = set(stops)
    for ln in lines:
        if ln == start:
            capturing = True
            continue
        if capturing:
            if ln in stops:
                break
            if ln in skip:
                continue
            out.append(ln)
    return out


def geodata_ports(html: str) -> list[dict]:
    ports, seen = [], set()
    for m in re.finditer(
        r'"id":(\d+),"lat":([\-0-9.]+),"lng":([\-0-9.]+),"title":"([^"]+)"', html):
        pid = int(m.group(1))
        if pid in seen:
            continue
        seen.add(pid)
        ports.append({"port_id": pid, "lat": float(m.group(2)),
                      "lng": float(m.group(3)),
                      "name": json.loads(f'"{m.group(4)}"')})
    return ports


def external_links(html: str) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    out, seen = [], set()
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if href.startswith("http") and "war-sanctions.gur.gov.ua" not in href:
            if href not in seen:
                seen.add(href)
                out.append(href)
    return out

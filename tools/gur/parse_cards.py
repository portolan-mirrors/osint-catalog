"""Parse the card-list layout GUR uses for its 'Aggressor's
Military-Industrial Complex' and 'Components in weapons' sections:
https://war-sanctions.gur.gov.ua/en/rostec,
https://war-sanctions.gur.gov.ua/en/uav/companies and
https://war-sanctions.gur.gov.ua/en/components/companies.

Each entity is one `<a>` link-card on a paginated listing page. The card
already carries every field this catalog needs: a Name line, zero or more
other label/value lines (a value is sometimes a single string and
sometimes a list of short items, such as uav/companies' Products), and an
optional multi-paragraph description. No detail-page visit is needed: the
listing page is the only page fetched.

Verified against saved copies of the three live pages on 2026-12-11. The
card wrapper's own CSS class differs between sections (`content-light-gray`
on rostec and uav/companies, `item-cell` on components/companies), so
`CARD_SELECTOR` lists both.
"""
from __future__ import annotations

import re

from bs4 import BeautifulSoup

CARD_SELECTOR = "a.content-light-gray, a.item-cell"


def _list_value(value_el) -> list[str] | None:
    """A value split across `<span class="d-inline-block">` items.

    GUR joins each item with a trailing '/' in its own nested span (see
    uav/companies' Products field). That separator span's text is dropped by
    reading only the direct text nodes of the outer span, not its own
    children's text.
    """
    spans = value_el.select("span.d-inline-block")
    if not spans:
        return None
    items = []
    for s in spans:
        txt = "".join(t for t in s.find_all(string=True, recursive=False)).strip()
        if txt:
            items.append(txt)
    return items or None


def _description(a) -> list[str] | None:
    """The free-text paragraphs under a card, split on `<br>`.

    GUR renders every paragraph inside one `.long-text-multiline` div,
    separated by `<br/>` tags rather than separate `<p>` elements.
    """
    desc_el = a.select_one(".long-text-multiline")
    if desc_el is None:
        return None
    parts: list[str] = []
    buf: list[str] = []
    for node in desc_el.children:
        if getattr(node, "name", None) == "br":
            parts.append("".join(buf).strip())
            buf = []
        else:
            buf.append(node if isinstance(node, str) else node.get_text())
    if buf:
        parts.append("".join(buf).strip())
    return [p for p in parts if p] or None


def parse_card_list(html: str) -> list[dict]:
    """One dict per card, keyed by GUR's own field labels plus three
    catalog-added keys: `source_url`, `photo_url`, `description`.

    A label's value is a list when the card renders it as separate spans
    (Products, on uav/companies), and a plain string otherwise, even when
    that string itself holds a comma-separated list (Sanctions, Weapons).
    A missing value is None, never a dropped key, so every card in one
    section's run carries the same keys.
    """
    soup = BeautifulSoup(html, "lxml")
    out = []
    for a in soup.select(CARD_SELECTOR):
        row: dict = {"source_url": a.get("href")}
        img = a.select_one("img.main-photo")
        row["photo_url"] = img.get("src") if img else None
        for line in a.select(".item-line"):
            label_el = line.select_one(".col-4.yellow")
            value_el = line.select_one(".col-8")
            if label_el is None or value_el is None:
                continue
            label = label_el.get_text(strip=True)
            listed = _list_value(value_el)
            row[label] = listed if listed is not None else (
                value_el.get_text(strip=True) or None)
        row["description"] = _description(a)
        out.append(row)
    return out


def last_page(html: str, section: str) -> int:
    """The highest `?page=N` GUR's own pagination links show for this
    section. Mirrors gur.parse_listing.last_page; GUR repeats the last page
    for a page number past the end, so a count alone cannot stop a walk."""
    nums = [int(x) for x in re.findall(rf"{re.escape(section)}\?page=(\d+)", html)]
    return max(nums) if nums else 1


def card_id(source_url: str | None) -> str | None:
    """GUR's own numeric id, the last path segment of a card's own link."""
    if not source_url:
        return None
    m = re.search(r"/(\d+)/?$", source_url)
    return m.group(1) if m else None

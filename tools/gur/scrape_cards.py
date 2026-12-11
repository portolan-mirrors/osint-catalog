"""Walk one card-list section of GUR's War and Sanctions portal and return
every card. Serves gur-rostec, gur-unmanned-systems and
gur-weapon-components, the way gur.scrape serves the five transport
collections.

The call graph is: scrape_section -> fetch (one page, on-disk cache) ->
parse_cards.parse_card_list (every card on one page).
"""
from __future__ import annotations

from pathlib import Path

from gur.fetch import fetch
from gur.parse_cards import card_id, last_page, parse_card_list

BASE = "https://war-sanctions.gur.gov.ua/en"

# A page that yields no new card ends the walk. GUR repeats the last page
# for a page number past the end, so a count alone does not stop it.
MAX_PAGES = 500


def listing_url(section: str, page: int) -> str:
    return f"{BASE}/{section}?page={page}"


def scrape_section(section: str, cache_dir, *, refresh: bool = False,
                    fetcher=fetch) -> list[dict]:
    """Every card across every page of one section, in page order.

    Deduplicates on each card's own `source_url`, which carries GUR's
    numeric id, so a card GUR repeats across two pages (seen on the
    transport sections when the page count shifts mid-walk) is kept once.
    """
    cache_dir = Path(cache_dir)
    out: list[dict] = []
    seen: set[str] = set()
    pages = MAX_PAGES
    page = 1
    while page <= pages:
        html = fetcher(listing_url(section, page), cache_dir, refresh=refresh)
        cards = parse_card_list(html)
        fresh = [c for c in cards if c.get("source_url") not in seen]
        if not fresh:
            break
        for c in fresh:
            seen.add(c["source_url"])
            c["gur_id"] = card_id(c["source_url"])
            out.append(c)
        if page == 1:
            pages = min(last_page(html, section), MAX_PAGES)
        page += 1
    return out

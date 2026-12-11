"""Walk the GUR War and Sanctions transport sections and return parsed rows.

This module holds `scrape_all`, the orchestrator that the parsers below it
serve. The scaffold commit of this repository overwrote the package module
with the old top-level entry script, so the function was lost. This file
reconstructs it against tests/gur/test_scrape.py, which fixes its contract.

The call graph is:

    scrape_all
      -> fetch            one page, with an on-disk cache
      -> parse_listing    the vessel ids on a listing page
      -> parse_vessel     one vessel detail page
      -> parse_masters    the master rows on a captains listing page

The caller passes `fetcher` to replace `fetch` in a test. The signature is
`fetcher(url, cache_dir, **kw)`.
"""
from pathlib import Path

from gur.fetch import fetch
from gur.parse_listing import last_page, ship_ids, shadow_fleet_ids
from gur.parse_masters import parse_masters
from gur.parse_vessel import parse_vessel

BASE = "https://war-sanctions.gur.gov.ua/en/transport"

# A listing page that yields nothing new ends the walk. GUR repeats the last
# page for a page number past the end, so a count alone does not stop it.
MAX_PAGES = 500


def listing_url(section: str, page: int) -> str:
    return f"{BASE}/{section}?page={page}"


def vessel_url(gur_id: str) -> str:
    return f"{BASE}/ships/{gur_id}"


def _walk_ids(section: str, extract, cache_dir, *, limit=None, refresh=False,
              fetcher=fetch) -> list[str]:
    """Collect ids from every listing page of one section, in page order."""
    out: list[str] = []
    seen: set[str] = set()
    pages = MAX_PAGES
    page = 1
    while page <= pages:
        html = fetcher(listing_url(section, page), cache_dir, refresh=refresh)
        found = extract(html)
        fresh = [i for i in found if i not in seen]
        if not fresh:
            break
        for i in fresh:
            seen.add(i)
            out.append(i)
            if limit is not None and len(out) >= limit:
                return out
        if page == 1:
            pages = min(last_page(html, section), MAX_PAGES)
        page += 1
    return out


def _walk_masters(cache_dir, *, refresh=False, fetcher=fetch) -> list[dict]:
    """Collect master rows from every captains listing page."""
    out: list[dict] = []
    seen: set[str] = set()
    pages = MAX_PAGES
    page = 1
    while page <= pages:
        html = fetcher(listing_url("captains", page), cache_dir, refresh=refresh)
        rows = parse_masters(html)
        fresh = [r for r in rows if r.get("name") and r["name"] not in seen]
        if not fresh:
            break
        for r in fresh:
            seen.add(r["name"])
            out.append(r)
        if page == 1:
            pages = min(last_page(html, "captains"), MAX_PAGES)
        page += 1
    return out


def scrape_all(cache_dir, *, limit=None, refresh=False, fetcher=fetch) -> dict:
    """Scrape the vessel and master tables.

    `limit` caps the number of vessels, which keeps a test run and a smoke
    run short. It does not cap the masters, because the master table is one
    listing and a partial copy of it is not useful.

    Every vessel row carries `shadow_fleet`. The flag is True when the
    vessel id also appears in the shadow-fleet section. GUR lists that
    section separately from the full ship list.
    """
    cache_dir = Path(cache_dir)

    shadow = set(_walk_ids("shadow-fleet", shadow_fleet_ids, cache_dir,
                           refresh=refresh, fetcher=fetcher))
    ids = _walk_ids("ships", ship_ids, cache_dir, limit=limit,
                    refresh=refresh, fetcher=fetcher)

    vessels = []
    for gur_id in ids:
        html = fetcher(vessel_url(gur_id), cache_dir, refresh=refresh)
        row = parse_vessel(html, gur_id)
        row["shadow_fleet"] = gur_id in shadow
        vessels.append(row)

    return {"vessels": vessels, "masters": _walk_masters(
        cache_dir, refresh=refresh, fetcher=fetcher)}

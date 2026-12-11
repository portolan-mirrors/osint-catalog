#!/usr/bin/env python3
"""frontlines/deepstatemap: DeepStateMap occupied territory and frontline (link-only).

DeepState's terms forbid mirroring its map data. This builder writes only
`collection.json`, `README.md` and `AGENTS.md`: no download, no data asset,
no tiles, no thumbnail. See the `deepstatemap` entry in
tools/sources.d/frontlines.json for the verified terms quote and its URL.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import osintcommon as mc  # noqa: E402

CID = "deepstatemap"

# The closest OPEN-licensed alternative in this catalog to a frontline/occupied-
# territory layer: UCDP's Georeferenced Event Dataset (open license), the
# standard open academic record of where conflict events occur. It is not a
# polygon of occupied territory, and it is not yet built, but it is the
# nearest open substitute this catalog's own registry offers today. See the
# report for why the polygon alternatives in the registry (priogrid-cells,
# views-forecasts) were set aside: both are share-alike-plus adjacent or a
# coarse analytical grid, not a closer match than UCDP GED's point events.
ALTERNATIVE_ID = "ucdp-ged"
ALTERNATIVE_REGISTRY_FILE = "conflict-events.json"
ALTERNATIVE_TITLE = "UCDP Georeferenced Event Dataset (open license, conflict events)"

# Ukraine's approximate extent, used only because this collection carries no
# data of its own to compute one from. [min lon, min lat, max lon, max lat].
UKRAINE_BBOX = [22.0, 44.3, 40.3, 52.5]

# The war DeepStateMap tracks the frontline of. Not computed (there is no
# data here to compute it from); it is the public start date of Russia's
# full-scale invasion, the same date this catalog's own
# bellingcat-ukraine-civilian-harm collection's earliest record falls on.
WAR_START = "2022-02-24T00:00:00Z"


def main() -> int:
    t = mc.entry(CID)
    alt_link = mc.REPO + f"/blob/main/tools/sources.d/{ALTERNATIVE_REGISTRY_FILE}"

    mc.write_collection(
        collection_id=CID,
        title="DeepStateMap: occupied territory and frontline (link-only)",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"[DeepState](https://deepstatemap.live/) publishes a near-live map of "
            f"occupied territory and the frontline in the war in Ukraine. Its own "
            f"terms, at [{t['license_url']}]({t['license_url']}), state: "
            f"\"{t['license_note']}\" This catalog therefore holds no DeepState data: "
            f"this record is metadata and links only. The closest open-licensed "
            f"alternative in this catalog is {mc.unbuilt_ref(ALTERNATIVE_ID, ALTERNATIVE_REGISTRY_FILE)}, "
            f"{ALTERNATIVE_TITLE}."
        ),
        keywords=["frontlines", "Ukraine", "Russia", "occupied territory",
                  "DeepStateMap", mc.license_keyword(CID)],
        bbox=UKRAINE_BBOX,
        temporal=(WAR_START, None),
        row_count=None,
        columns=[],
        data_path=None,
        data_title=None,
        pmtiles_path=None,
        pmtiles_title=None,
        styles=[],
        primary_geometry=None,
        extra_links=[
            {"rel": "related", "href": alt_link, "type": "text/html",
             "title": f"{ALTERNATIVE_TITLE}: the closest open alternative in this "
                      f"catalog (registry entry, not yet built)"},
        ],
    )

    body = f"""## What this is

{mc.license_notice(CID)}

[DeepState](https://deepstatemap.live/) (DEEPSTATEUATECH LLC) maintains a
near-live map of occupied territory and the frontline in the war in
Ukraine, drawn from open-source reporting. Its own terms page,
[{t['license_url']}]({t['license_url']}), states:

> {t['license_note']}

The same page states the Copyright Holder owns the exclusive property and
non-property rights to the map objects, and that commercial use needs
DeepState's prior written approval. This catalog has not sought that
approval, so it holds no DeepState data, tiles, or thumbnail rendered from
DeepState's map. This record carries only this metadata, this README and
AGENTS.md.

## The closest open alternative in this catalog

{mc.unbuilt_ref(ALTERNATIVE_ID, ALTERNATIVE_REGISTRY_FILE)}, the
{ALTERNATIVE_TITLE}. It records individual conflict events with a
location and a date rather than a continuous frontline or occupied-territory
polygon, so it answers a different question (what happened, where and when)
than DeepState's map (who currently holds this ground). It is the nearest
open-licensed substitute this catalog's own registry currently offers.
[`gur-ports`]({mc.browser_url(mc.coll_path('gur-ports') + '/collection.json')})
and the rest of the `shadow-fleet-sanctions` group are already built in
this catalog and cover the same war, but as sanctions designations, not
territory.

## What this must not be used for

This record has no incident data of its own, so there is nothing here to
misuse for targeting or harassment. If a reader wants DeepState's own map,
they must go to [deepstatemap.live](https://deepstatemap.live/) directly
and accept DeepState's own terms.

## Where to raise a problem

A correction to this record's metadata (a stale link, a changed license
clause) belongs in [an issue]({mc.REPO}/issues) on this repository.
"""
    mc.write_readme(CID, body)

    agents = f"""# deepstatemap

## What this collection carries

Nothing. No GeoParquet, no PMTiles, no styles, no thumbnail. `mc.has_data(
"{CID}")` is `False` because this collection's `mode` is `link-only` in
tools/sources.d/frontlines.json. `mc.write_collection()` refuses a data
asset for a `link-only` collection id, so there is no path in this builder
that could add one by accident.

## Why

DeepState's terms, quoted in full in README.md and in the registry's
`license_note`, forbid "unauthorized distribution, publication, proxying,
or other methods of transferring the API to third parties." Mirroring the
map data here would be exactly that.

## If you need DeepState's actual data

Go to [deepstatemap.live](https://deepstatemap.live/) and
[api.deepstatemap.live](https://api.deepstatemap.live/) directly, and read
DeepState's own terms at
[{t['license_url']}]({t['license_url']}) before using anything from them.
Do not add a fetch of DeepState's API to this builder: that would make this
catalog the proxy the terms forbid.

## The open alternative this record points to

{mc.unbuilt_ref(ALTERNATIVE_ID, ALTERNATIVE_REGISTRY_FILE)}. Once it is
built, join it to the rest of this catalog on `event_date` and geometry
following the pattern in the root AGENTS.md; there is no query to run
against *this* collection, because it has no data.
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md (link-only, no data)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

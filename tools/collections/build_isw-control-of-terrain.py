#!/usr/bin/env python3
"""frontlines/isw-control-of-terrain: ISW/CTP assessed control of terrain in
Ukraine (link-only).

ISW's own licenseInfo on the ArcGIS item forbids use without ISW's written
consent. This builder writes only `collection.json`, `README.md` and
`AGENTS.md`: no download, no data asset, no tiles, no thumbnail. See the
`isw-control-of-terrain` entry in tools/sources.d/frontlines.json for the
verified terms quote and its URL. Do not fetch understandingwar.org or the
ArcGIS item for this collection: ISW's site refused an automated fetch in
an earlier pass, and the quote already on file is everything this builder
needs.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import osintcommon as mc  # noqa: E402

CID = "isw-control-of-terrain"

# The closest OPEN-licensed alternative in this catalog: UCDP's
# Georeferenced Event Dataset (open license). Same choice and the same
# reasoning as tools/collections/build_deepstatemap.py: it is not a
# polygon of controlled territory, and it is not yet built, but it is the
# nearest open substitute the registry currently offers for understanding
# the ground situation in this war without ISW's proprietary assessment.
ALTERNATIVE_ID = "ucdp-ged"
ALTERNATIVE_REGISTRY_FILE = "conflict-events.json"
ALTERNATIVE_TITLE = "UCDP Georeferenced Event Dataset (open license, conflict events)"

# Ukraine's approximate extent, used only because this collection carries no
# data of its own to compute one from. [min lon, min lat, max lon, max lat].
UKRAINE_BBOX = [22.0, 44.3, 40.3, 52.5]

# The war ISW's control-of-terrain assessment tracks. Not computed (there is
# no data here to compute it from); it is the public start date of Russia's
# full-scale invasion, the same date this catalog's own
# bellingcat-ukraine-civilian-harm collection's earliest record falls on.
WAR_START = "2022-02-24T00:00:00Z"


def main() -> int:
    t = mc.entry(CID)
    alt_link = mc.REPO + f"/blob/main/tools/sources.d/{ALTERNATIVE_REGISTRY_FILE}"

    mc.write_collection(
        collection_id=CID,
        title="ISW/CTP assessed control of terrain in Ukraine (link-only)",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"The [Institute for the Study of War (ISW) and AEI Critical Threats]"
            f"(https://www.understandingwar.org/) publish a daily assessment of "
            f"who controls which ground in the war in Ukraine. Its licenseInfo, "
            f"recorded on the ArcGIS item at [{t['license_url']}]({t['license_url']}), "
            f"states: \"{t['license_note']}\" This catalog therefore holds no ISW "
            f"geodata: this record is metadata and links only. The closest "
            f"open-licensed alternative in this catalog is "
            f"{mc.unbuilt_ref(ALTERNATIVE_ID, ALTERNATIVE_REGISTRY_FILE)}, "
            f"{ALTERNATIVE_TITLE}."
        ),
        keywords=["frontlines", "Ukraine", "Russia", "control of terrain",
                  "ISW", "Critical Threats", mc.license_keyword(CID)],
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

The [Institute for the Study of War (ISW) and AEI Critical Threats](https://www.understandingwar.org/)
publish a daily assessed-control-of-terrain
layer for the war in Ukraine, as an ArcGIS item. That item's own
`licenseInfo`, read from the ArcGIS REST API and the rendered item page
(both at [{t['license_url']}]({t['license_url']})), states:

> {t['license_note']}

The same field states: "This geodata is the exclusive intellectual
property of the Institute for the Study of War (ISW)." This catalog has
not sought ISW's written consent, so it holds no ISW geodata, tiles, or
thumbnail rendered from ISW's map. This record carries only this
metadata, this README and AGENTS.md.

## The closest open alternative in this catalog

{mc.unbuilt_ref(ALTERNATIVE_ID, ALTERNATIVE_REGISTRY_FILE)}, the
{ALTERNATIVE_TITLE}. It records individual conflict events with a
location and a date rather than a continuous controlled-territory polygon,
so it answers a different question (what happened, where and when) than
ISW's assessment (who currently holds this ground). It is the nearest
open-licensed substitute this catalog's own registry currently offers.
[`gur-ports`]({mc.browser_url(mc.coll_path('gur-ports') + '/collection.json')})
and the rest of the `shadow-fleet-sanctions` group are already built in
this catalog and cover the same war, but as sanctions designations, not
territory.

## What this must not be used for

This record has no incident data of its own, so there is nothing here to
misuse for targeting or harassment. If a reader wants ISW's own
assessment, they must go to
[understandingwar.org](https://www.understandingwar.org/) or the ArcGIS
item directly and seek ISW's written consent, as its terms require.

## Where to raise a problem

A correction to this record's metadata (a stale link, a changed license
clause) belongs in [an issue]({mc.REPO}/issues) on this repository.
"""
    mc.write_readme(CID, body)

    agents = f"""# isw-control-of-terrain

## What this collection carries

Nothing. No GeoParquet, no PMTiles, no styles, no thumbnail. `mc.has_data(
"{CID}")` is `False` because this collection's `mode` is `link-only` in
tools/sources.d/frontlines.json. `mc.write_collection()` refuses a data
asset for a `link-only` collection id, so there is no path in this builder
that could add one by accident.

## Why

ISW's own `licenseInfo` for this ArcGIS item, quoted in full in README.md
and in the registry's `license_note`, states the geodata "is the exclusive
intellectual property of" ISW and may not be used without ISW's written
consent. Mirroring it here would need that consent, which this catalog
does not have.

## Do not fetch ISW's site for this collection

understandingwar.org returned HTTP 403 to an automated fetch in an earlier
pass, and a separate agent was correctly blocked when it tried to work
around that. The terms quote already on file in
tools/sources.d/frontlines.json is everything this builder needs. Do not
add a fetch of understandingwar.org or the ArcGIS item to this builder.

## If you need ISW's actual data

Go to [understandingwar.org](https://www.understandingwar.org/) and the
ArcGIS item at
[{t['license_url']}]({t['license_url']}) directly, and seek ISW's written
consent before using anything from them.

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

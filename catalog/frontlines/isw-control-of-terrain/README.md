# ISW/CTP assessed control of terrain in Ukraine (link-only)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/frontlines/isw-control-of-terrain/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

**No data is mirrored here.** The producer's terms forbid redistribution, so this collection holds the metadata and links to the producer's own download page. License: [ISW ArcGIS item license statement (no use without written consent)](https://www.arcgis.com/home/item.html?id=9f04944a2fe84edab9da31750c2b15eb).

## What this is

**No data is mirrored here.** The producer's terms forbid redistribution, so this collection holds the metadata and links to the producer's own download page. License: [ISW ArcGIS item license statement (no use without written consent)](https://www.arcgis.com/home/item.html?id=9f04944a2fe84edab9da31750c2b15eb).

The [Institute for the Study of War (ISW) and AEI Critical Threats](https://www.understandingwar.org/)
publish a daily assessed-control-of-terrain
layer for the war in Ukraine, as an ArcGIS item. That item's own
`licenseInfo`, read from the ArcGIS REST API and the rendered item page
(both at [https://www.arcgis.com/home/item.html?id=9f04944a2fe84edab9da31750c2b15eb](https://www.arcgis.com/home/item.html?id=9f04944a2fe84edab9da31750c2b15eb)), states:

> 'You may not use this geodata without the written consent of ISW.'

The same field states: "This geodata is the exclusive intellectual
property of the Institute for the Study of War (ISW)." This catalog has
not sought ISW's written consent, so it holds no ISW geodata, tiles, or
thumbnail rendered from ISW's map. This record carries only this
metadata, this README and AGENTS.md.

## The closest open alternative in this catalog

`conflict-events/ucdp-ged` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/conflict-events.json)), the
UCDP Georeferenced Event Dataset (open license, conflict events). It records individual conflict events with a
location and a date rather than a continuous controlled-territory polygon,
so it answers a different question (what happened, where and when) than
ISW's assessment (who currently holds this ground). It is the nearest
open-licensed substitute this catalog's own registry currently offers.
[`gur-ports`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/collection.json)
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
clause) belongs in [an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this repository.

## Files

None. This collection carries no data assets; see the license notice above and the
`source`-role link in [collection.json](collection.json) for the producer's own download.

## Source and license

Producer: [Institute for the Study of War (ISW) and AEI Critical Threats](https://www.understandingwar.org/).
Original source: [ISW/CTP assessed control of terrain in Ukraine](https://www.understandingwar.org/).

Mirrored release: **see collection.json `updated`**.

License: [ISW ArcGIS item license statement (no use without written consent)](https://www.arcgis.com/home/item.html?id=9f04944a2fe84edab9da31750c2b15eb). 'You may not use this geodata without the written consent of ISW.'

Attribution: *could not verify. No producer-specified attribution wording was found in the ArcGIS item's metadata; its licenseInfo requires written consent before use at all.*

Cite as: *ISW/CTP assessed control of terrain in Ukraine.*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

# DeepStateMap: occupied territory and frontline (link-only)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/frontlines/deepstatemap/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

**No data is mirrored here.** The producer's terms forbid redistribution, so this collection holds the metadata and links to the producer's own download page. License: [DeepStateMap terms of use (no redistribution without written consent)](https://deepstatemap.live/license-en.html).

## What this is

**No data is mirrored here.** The producer's terms forbid redistribution, so this collection holds the metadata and links to the producer's own download page. License: [DeepStateMap terms of use (no redistribution without written consent)](https://deepstatemap.live/license-en.html).

[DeepState](https://deepstatemap.live/) (DEEPSTATEUATECH LLC) maintains a
near-live map of occupied territory and the frontline in the war in
Ukraine, drawn from open-source reporting. Its own terms page,
[https://deepstatemap.live/license-en.html](https://deepstatemap.live/license-en.html), states:

> 'Unauthorized distribution, publication, proxying, or other methods of transferring the API to third parties are prohibited.'

The same page states the Copyright Holder owns the exclusive property and
non-property rights to the map objects, and that commercial use needs
DeepState's prior written approval. This catalog has not sought that
approval, so it holds no DeepState data, tiles, or thumbnail rendered from
DeepState's map. This record carries only this metadata, this README and
AGENTS.md.

## The closest open alternative in this catalog

`conflict-events/ucdp-ged` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/conflict-events.json)), the
UCDP Georeferenced Event Dataset (open license, conflict events). It records individual conflict events with a
location and a date rather than a continuous frontline or occupied-territory
polygon, so it answers a different question (what happened, where and when)
than DeepState's map (who currently holds this ground). It is the nearest
open-licensed substitute this catalog's own registry currently offers.
[`gur-ports`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/collection.json)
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
clause) belongs in [an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this repository.

## Files

None. This collection carries no data assets; see the license notice above and the
`source`-role link in [collection.json](collection.json) for the producer's own download.

## Source and license

Producer: [DeepState](https://deepstatemap.live/).
Original source: [DeepStateMap occupied territory and frontline](https://deepstatemap.live/).

Mirrored release: **see collection.json `updated`**.

License: [DeepStateMap terms of use (no redistribution without written consent)](https://deepstatemap.live/license-en.html). 'Unauthorized distribution, publication, proxying, or other methods of transferring the API to third parties are prohibited.'

Attribution: *'Visual materials containing a text reference, the DeepStateMap.live logo, or a direct link to the Objects may be freely used for both commercial and non-commercial purposes.' The same clause applies to textual materials. (https://deepstatemap.live/license-en.html)*

Cite as: *DeepStateMap occupied territory and frontline.*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

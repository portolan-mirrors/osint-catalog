# deepstatemap

## What this collection carries

Nothing. No GeoParquet, no PMTiles, no styles, no thumbnail. `mc.has_data(
"deepstatemap")` is `False` because this collection's `mode` is `link-only` in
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
[https://deepstatemap.live/license-en.html](https://deepstatemap.live/license-en.html) before using anything from them.
Do not add a fetch of DeepState's API to this builder: that would make this
catalog the proxy the terms forbid.

## The open alternative this record points to

`conflict-events/ucdp-ged` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/conflict-events.json)). Once it is
built, join it to the rest of this catalog on `event_date` and geometry
following the pattern in the root AGENTS.md; there is no query to run
against *this* collection, because it has no data.

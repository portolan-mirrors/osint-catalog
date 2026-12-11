# isw-control-of-terrain

## What this collection carries

Nothing. No GeoParquet, no PMTiles, no styles, no thumbnail. `mc.has_data(
"isw-control-of-terrain")` is `False` because this collection's `mode` is `link-only` in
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
[https://www.arcgis.com/home/item.html?id=9f04944a2fe84edab9da31750c2b15eb](https://www.arcgis.com/home/item.html?id=9f04944a2fe84edab9da31750c2b15eb) directly, and seek ISW's written
consent before using anything from them.

## The open alternative this record points to

`conflict-events/ucdp-ged` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/conflict-events.json)). Once it is
built, join it to the rest of this catalog on `event_date` and geometry
following the pattern in the root AGENTS.md; there is no query to run
against *this* collection, because it has no data.

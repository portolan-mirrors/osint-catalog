# Reference: Overture Maps divisions (place names and centroids)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/reference/ref-overture/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [Open Data Commons Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Share-alike: attribution is required, and a database derived from this one must be released under the same terms.

## What this points at

The [Overture mirror](https://nlebovits.github.io/overture-portolan/catalog.json)
republishes Overture Maps' global buildings, transportation, places,
addresses, divisions and base layers. This collection carries no data of
its own: it names the [`divisions/division`](https://nlebovits.github.io/overture-portolan/divisions/division/collection.json)
dataset, place points with a name, an admin level and (for many rows) a
population.

## Why divisions, not buildings

Registry-reuse.md's original pairing idea for Overture was "buildings
under a damage point". That turned out not to be a dataset this
collection's recipe could read quickly:

- Overture's raw `building` release has 512 part files globally, no bbox
  covering column and no spatial index. A plain attribute-free glob count
  across all 512 files, prefiltered only by a bbox struct, was still
  running after an estimated 7 minutes and was killed (tested 2026-12-11).
- `division_area` (the polygon version of this collection, administrative
  *boundaries* rather than points) has only 8 part files, but its polygons
  are extremely detailed (10,000+ vertices for a single Ukrainian oblast).
  Fetching all 27 Ukrainian oblast polygons and joining them to UCDP events
  by `ST_Within` took 95-191 seconds across repeated tests, win or lose on
  how many polygons or points were involved; even one polygon against 500
  points took over two minutes.
- `division` (this collection's choice) is one single part file, holds
  simple points instead of polygons, and the same join (nearest named
  place, not polygon containment) runs in under 10 seconds.

The trade-off: a point join finds the *nearest* named place, not the place
whose polygon actually contains the event. Near an oblast border, the
nearest centroid is not always the containing oblast. Treat the oblast name
below as a label, not a certified containment result; `reference/
ref-fieldmaps-admin` gives the polygon-accurate version of this same join
for Ukraine ADM1, at a comparable (about 5 second) runtime, because
FieldMaps' per-country ADM1 file is far smaller and far less detailed than
Overture's global release.

## What the recipe found

Nearest-point join from every `conflict-events/ucdp-ged` Ukraine event to
one of 27 named oblast points, in 7.8 seconds:

| Oblast (nearest point) | Population | Events | Deaths (`best`) |
|---|---|---|---|
| Донецька область | 4,200,461 | 19,804 | 136,738 |
| Луганська область | 2,121,322 | 5,486 | 21,439 |
| Запорізька область | n/a | 3,625 | 8,646 |
| Херсонська область | n/a | 3,367 | 7,755 |
| Харківська область | n/a | 2,990 | 7,928 |
| Кіровоградська область | 903,712 | 1,545 | 173,259 |
| Дніпропетровська область | 3,261,974 | 1,114 | 2,237 |
| Сумська область | n/a | 817 | 2,236 |
| Миколаївська область | 1,090,492 | 633 | 1,642 |
| Київ | 2,908,249 | 312 | 3,108 |

## What this must not be used for

This collection carries no incident data of its own. The join above uses
`conflict-events/ucdp-ged`, whose own README states its use restrictions;
a nearest-named-place label is not a verified administrative assignment.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`part-00000-042a5a03-8f91-5458-896a-b4ace19097d9-c000.zstd.parquet`](https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/release/2026-11-18.0/theme=divisions/type=division/part-00000-042a5a03-8f91-5458-896a-b4ace19097d9-c000.zstd.parquet) | hosted by the upstream catalog |

This collection carries no data of its own (AGENTS.md "Three collection
modes": mode `reference`). The asset above is the upstream's own file, named
here so the collection satisfies rashid PTL-AST-007 honestly rather than by
inventing a local copy. The [agent guide](AGENTS.md) has the tested query
that joins it to this catalog's own collections.

## Source and license

Producer: [Overture Maps Foundation](https://overturemaps.org).
Original source: [Overture Maps: divisions (administrative place names and centroids)](https://nlebovits.github.io/overture-portolan/divisions/division/collection.json).

Mirrored release: **see collection.json `updated`**.

License: [Open Data Commons Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/). 

Attribution: *Overture Maps Foundation*

Cite as: *Overture Maps: divisions (administrative place names and centroids).*

This catalog hosts no copy of this data. This collection points at the
upstream and gives a tested query that joins it to this catalog's own
collections; it is not a mirror, a slice or a conversion, so there is no
"changes from the source" to report.
The producer does not endorse this catalog.

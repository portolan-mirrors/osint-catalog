# Reference: UNOSAT Rapid Mapping Archive, combined damage sites

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/reference/ref-unosat/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [CC BY-SA (as the source states it; the archive mixes CC BY-SA, CC BY 4.0 and CC BY IGO 3.0 rows, and always excludes CC BY-NC-SA rows)](https://opendefinition.org/licenses/cc-by-sa/). Share-alike: attribution is required, and a database derived from this one must be released under the same terms.

## What this points at

This catalog's own `damage-assessments/unosat-gaza-damage` and
`unosat-ukraine-damage` are filtered slices of one upstream table,
[`combined/damage-sites`](https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/collection.json): 5,916,005 rows
across 114 distinct crisis events worldwide, each carrying
its own `license` column (the combined table mixes CC BY-SA, CC BY 4.0 and
CC BY IGO 3.0 rows, and always excludes CC BY-NC-SA rows). This collection
carries no data of its own: it names that full table, so a reader can see
what else UNOSAT has mapped without this catalog mirroring it.

## What the recipe found

Every event in the archive other than the three this catalog has already
sliced (CE20231007PSE, CE20210515PSE, CE20220223UKR), by row count, in 8.7
seconds:

| Event code | Event | License | Rows |
|---|---|---|---|
| FL20231105SOM | fl20231105som | CC-BY-SA | 2,105,124 |
| FL20230606UKR | fl20230606ukr | CC-BY-SA | 684,690 |
| FL20231124KEN | fl20231124ken | CC-BY-SA | 655,485 |
| CE20130604SYR | ce20130604syr | CC-BY-SA | 315,025 |
| FL20240426KEN | fl20240426ken | CC-BY-SA | 226,608 |
| FL20221019TCD | fl20221019tcd | CC-BY-SA | 216,654 |
| EQ20250328MMR | eq20250328mmr | CC-BY-SA | 135,981 |
| FL20240820TCD | fl20240820tcd | CC-BY-SA | 76,006 |
| TC20161003HTI | tc20161003hti | CC-BY-SA | 70,256 |
| FL20250812CPV | fl20250812cpv | CC-BY-SA | 51,237 |

A reader who needs one of these could build a new slice collection in the
`damage-assessments` group, following the pattern the Gaza and Ukraine
slices already set: filter by `event_code`, keep the upstream's own
`license` column, and add a `derived_from` link back to this table.

## What this must not be used for

This collection carries no data of its own. UNOSAT's own damage
assessments are satellite-derived and unverified ground truth; any slice
built from this table should carry the same caveat its own README states.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`damage-sites.parquet`](https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/damage-sites.parquet) | hosted by the upstream catalog |

This collection carries no data of its own (AGENTS.md "Three collection
modes": mode `reference`). The asset above is the upstream's own file, named
here so the collection satisfies rashid PTL-AST-007 honestly rather than by
inventing a local copy. The [agent guide](AGENTS.md) has the tested query
that joins it to this catalog's own collections.

## Source and license

Producer: [United Nations Satellite Centre (UNOSAT)](https://unosat.org/).
Original source: [UNOSAT Rapid Mapping Archive: combined damage sites (all events)](https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/collection.json).

Mirrored release: **see collection.json `updated`**.

License: [CC BY-SA (as the source states it; the archive mixes CC BY-SA, CC BY 4.0 and CC BY IGO 3.0 rows, and always excludes CC BY-NC-SA rows)](https://opendefinition.org/licenses/cc-by-sa/). 

Attribution: *UNITAR-UNOSAT, Rapid Mapping Archive*

Cite as: *UNOSAT Rapid Mapping Archive: combined damage sites (all events).*

This catalog hosts no copy of this data. This collection points at the
upstream and gives a tested query that joins it to this catalog's own
collections; it is not a mirror, a slice or a conversion, so there is no
"changes from the source" to report.
The producer does not endorse this catalog.

# Reference: UN/LOCODE port locations (maritime-data-catalog)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/reference/ref-maritime/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [Mixed: UN/LOCODE itself CC BY 4.0, most coordinates ODbL via OpenStreetMap/Nominatim (the more restrictive of the two, so this entry carries the ODbL link and the share-alike class)](https://opendatacommons.org/licenses/odbl/1-0/). Share-alike: attribution is required, and a database derived from this one must be released under the same terms.

## What this points at

[maritime-data-catalog](https://github.com/portolan-mirrors/maritime-data-catalog)
is the sibling catalog this catalog's own tooling and gates were copied
from (AGENTS.md "Siblings to copy"). This collection carries no data of
its own: it names maritime-data-catalog's
[`ports/un-locode`](https://data.source.coop/portolan-mirrors/maritime-data-catalog/ports/un-locode/collection.json) collection, `116,095` UN/LOCODE
locations of which `17,531` are recorded as maritime ports
(maritime-data-catalog, verified by DuckDB query 2026-12-12).

## Why UN/LOCODE, not the EEZ collection

Registry-reuse.md's original idea for this pairing was "which jurisdiction
is this port call in", answered by maritime-data-catalog's Exclusive
Economic Zone collection. That collection's own description states it is
**metadata only, for now**: the GeoParquet, the subdivided companion and
the PMTiles are built but not published, because VLIZ (the EEZ producer)
asks that its products not be made downloadable elsewhere, and
maritime-data-catalog has not yet had an answer from VLIZ on a republished
derivative. There is nothing there this recipe could query. `ports/
un-locode` is the maritime-data-catalog collection that is actually
published and actually answers a useful question for this catalog's
shadow-fleet data: a port identifier, independent of GUR's own naming.

## What the recipe found

The nearest UN/LOCODE port to each of this catalog's 126
Russian `shadow-fleet-sanctions/gur-ports` rows, in 7.0
seconds:

| GUR port | UN/LOCODE | LOCODE name | Distance (m) |
|---|---|---|---|
| Kholmsk | `RUKHO` | Kholmsk | 0 |
| Yuzhnaya Ozereyevka Terminal | `RUCPC` | Cpc Terminal | 15 |
| Vladivostok | `RUVVO` | Vladivostok | 552 |
| Tuapse | `RUTUA` | Tuapse | 595 |
| Prigorodnoye | `RUPGN` | Prigorodnoye | 614 |
| Kozmino | `RUKZM` | Kozmino Port | 693 |
| Belushya Bay | `RUBEL` | Belushye | 845 |
| Pionerskiy | `RUPNY` | Pionerskiy | 867 |
| Dudinka | `RUDUD` | Dudinka | 936 |
| Vanino | `RUVNN` | Vanino | 1,036 |

Several matches land within a few hundred metres or less, which is close
enough to treat GUR's own coordinate and the independently sourced
UN/LOCODE coordinate as agreeing on the same place.

## What this must not be used for

This collection carries no data of its own. The join above uses
`shadow-fleet-sanctions/gur-ports`, whose own README states that GUR's
positions are unverified by this catalog; a close UN/LOCODE match
corroborates a position, it does not itself verify a sanctions
designation.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`un-locode.parquet`](https://data.source.coop/portolan-mirrors/maritime-data-catalog/ports/un-locode/un-locode.parquet) | upstream |

Pixel grid, CRS and per-band data type, nodata and statistics: `proj:` and
`raster:bands` on the data asset in [collection.json](collection.json). The
[agent guide](AGENTS.md) has the sampling recipes and the quirks.

## Source and license

Producer: [United Nations Economic Commission for Europe (UNECE)](https://unece.org/trade/cefact/UNLOCODE-Download).
Original source: [UN/LOCODE locations (ports), maritime-data-catalog mirror](https://data.source.coop/portolan-mirrors/maritime-data-catalog/ports/un-locode/collection.json).

Mirrored release: **see collection.json `updated`**.

License: [Mixed: UN/LOCODE itself CC BY 4.0, most coordinates ODbL via OpenStreetMap/Nominatim (the more restrictive of the two, so this entry carries the ODbL link and the share-alike class)](https://opendatacommons.org/licenses/odbl/1-0/). UN/LOCODE itself is CC BY 4.0, but most of this table's coordinates come from OpenStreetMap via Nominatim (ODbL), and a `coordinate_source` column on every row records which licence applies to that row's position. ODbL is the more restrictive of the two, so this reference pointer carries the share-alike class.

Attribution: *UNECE UN/LOCODE (CC BY 4.0); coordinates (c) OpenStreetMap contributors (ODbL) via Nominatim; aliases and some coordinates from Wikidata (CC0); compiled by cristan/improved-un-locodes; republished by Portolan Mirrors*

Cite as: *UN/LOCODE locations (ports), maritime-data-catalog mirror.*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

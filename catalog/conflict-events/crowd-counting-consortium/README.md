# Crowd Counting Consortium (CCC) U.S. protest events

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/crowd-counting-consortium/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).

## What a row is

One row per US protest event CCC recorded in its current (Phase 3, 2025-)
Harvard Dataverse dataset. CCC also publishes 2 earlier period datasets,
2017-2020 and 2021-2024, as separate Dataverse records this collection
does not read.

## Coverage

| Measure | Value |
|---|---|
| Events | 63,147 |
| With a position | 63,147 (0 row(s) carry no coordinate) |
| States and territories | 55 |
| Date range | 2025-01-01 to 2026-05-31 |
| Online-only events | 51 |
| Total fatalities (derived, summed) | 5, in 5 row(s) |

By political valence: left-wing (44,086), other/neither (17,782), right-wing (1,279).

By crowd-size category: `unknown` (43,948), `1-99` (8,019), `100-999` (8,526), `1,000-9,999` (2,489), `10,000+` (165).

States and territories with the most events: CA (9,495), NY (5,583), MA (4,050), WA (2,701), WI (2,674), FL (2,409), IN (1,849), TX (1,786).

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Coordinates are a locality centroid, never an address

Crowd Counting Consortium Phase 2 (2021-2024) Data Dictionary, https://dataverse.harvard.edu/api/access/datafile/10808409 (the field-level data dictionary CCC's Harvard Dataverse publishes; the current Phase 3 dataset carries a renamed but equivalent set of fields, documented instead in 'CCC Coding Guidelines Phase 3 2025.docx', https://dataverse.harvard.edu/api/access/datafile/14059540) documents `lat`/`lon` as "Latitude [or Longitude] of locality
in which the event took place, as resolved by Google Maps Geocoding API.
Note that this is not based on address or landmark-level information
where that is given, only on the name of the city or town." The `location`
column frequently carries a specific street address, intersection or
landmark (CCC's own Phase 3 Coding Guidelines instruct coders to record
one where available), but the coordinate behind it is only ever the city
or town. This catalog's AGENTS.md rule against geocoding more precisely
than the producer applies directly: `geo_precision` is `locality` for
every row in this collection, and this catalog has not attempted to
geocode `location` into a sharper point.

## Quirks

- **No producer row id.** CCC publishes no stable per-row identifier.
  `event_id` is a sequential number this catalog assigns in a fixed sort
  order at build time; see its column description for exactly what that
  means for a rebuild.
- **`resolved_state` has known geocoding glitches**, confirmed in this
  release: some Puerto Rico and US Virgin Islands rows resolve to a city
  name ('San Juan', 'Mayagüez', 'St Croix', 'St John', 'St Thomas')
  instead of a 2-letter state/territory code, and 1 Puerto Rico locality
  appears with 2 different character encodings of the same name across
  different rows. This catalog's `iso3` is built from the coder-entered
  `state` column instead, which is clean.
- **`participant_deaths` and `police_deaths` hold free text in a handful
  of rows.** 13 row(s) in this release carry a non-numeric
  value in one of those 2 columns (an apparent producer data-entry error:
  a stray narrative sentence, or in 1 case the single word "bookmark",
  rather than a death count). This catalog's derived `fatalities` column
  treats such a value as 0, the same as a true absence of reported deaths;
  it does not guess a number from free text. A query that needs certainty
  here should read `participant_deaths`/`police_deaths` directly and
  check for a value that fails `TRY_CAST(... AS DOUBLE)`.
- **`arrests`, `participant_injuries`, `police_injuries` and
  `property_damage` are text, not numbers**, because CCC itself records
  an exact count, an ambiguous phrase ("more than 5", "unspecified"), or
  occasionally a longer free-text note in each of these.
- **`source_url` is not always a URL.** It aliases `source1`, and CCC's
  own convention allows a short description ("eyewitness",
  "correspondence") there instead of a web address.

## What this must not be used for

Do not use this collection to target anything or anyone. It records
reported protest events, including who organized them, who attended, and
what they were about. Positions are a locality centroid as CCC's own
geocoding produced it, not a verified address; this catalog has not
verified any position, participant count, organization name or claim.
`notables` can name a real, identifiable person who attended a protest
lawfully: do not use this collection for surveillance or harassment of
anyone it names.

## Licence

License: [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).

See the group README for what each licence class means.

## Where to fix the data

Errors in the event coding belong upstream, with the Crowd Counting
Consortium, through [ash.harvard.edu/programs/crowd-counting-consortium](https://ash.harvard.edu/programs/crowd-counting-consortium/).
A conversion error in this collection belongs in
[an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this repository.

## Further reading

- [Crowd Counting Consortium program page](https://ash.harvard.edu/programs/crowd-counting-consortium/)
- [Harvard Dataverse record (Phase 3, 2025-)](https://doi.org/10.7910/DVN/RI9JFU)
- Crowd Counting Consortium Phase 2 (2021-2024) Data Dictionary, https://dataverse.harvard.edu/api/access/datafile/10808409 (the field-level data dictionary CCC's Harvard Dataverse publishes; the current Phase 3 dataset carries a renamed but equivalent set of fields, documented instead in 'CCC Coding Guidelines Phase 3 2025.docx', https://dataverse.harvard.edu/api/access/datafile/14059540)
- Citation: Crowd Counting Consortium, crowdcounting.org, accessed 2026-12-11.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`crowd-counting-consortium.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/crowd-counting-consortium/crowd-counting-consortium.parquet) | 3.6 MB |
| PMTiles | [`crowd-counting-consortium.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/crowd-counting-consortium/crowd-counting-consortium.pmtiles) | 1.2 MB |

Row count: 63,147 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Political valence (default) | Colour by `valence_label`: left-wing, right-wing or other/neither, CCC's own coder judgment. The default: it is the first reading of US protest data a reader asks for. |
| Event type | Colour by `event_type`, the 10 largest of the many semicolon-joined combinations CCC records (demonstration, march, rally, strike and more). Every other combination falls back to gray. |
| Crowd size | Colour by `size_cat_label`, CCC's own order-of-magnitude crowd-size category. |
| Property damage | Colour by `property_damage_any`: whether protesters reportedly caused any property damage. |
| Fatalities | Colour by the derived `fatalities` column. Red, this catalog's palette reserves it for fatalities and destruction only. Only 5 of 63,147 rows carry any. |

## Source and license

Producer: [Crowd Counting Consortium (Harvard Kennedy School / UConn)](https://ash.harvard.edu/programs/crowd-counting-consortium/).
Original source: [Crowd Counting Consortium protest events (US, 2017-)](https://dataverse.harvard.edu/dataverse/crowdcountingconsortium).
Original files:

- [CCC Phase 3 (2025-) public CSV](https://dataverse.harvard.edu/api/access/datafile/14226873)

Mirrored release: **Phase 3, 2025-**.

License: [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Confirmed 2026-12-11 via the Dataverse API for the current dataset, doi:10.7910/DVN/RI9JFU ('Crowd Counting Consortium U.S. Protest Event Data, 2025-'): license field is {"name":"CC0 1.0","uri":"http://creativecommons.org/publicdomain/zero/1.0"}, with no restricting notesText (unlike POLECAT on the same platform). ash.harvard.edu/programs/crowd-counting-consortium confirms Harvard Dataverse as the canonical host ('The data and associated documentation are shared via the Harvard Dataverse') and gives this citation guidance: 'Please include a citation to the Crowd Counting Consortium such as: Crowd Counting Consortium, crowdcounting.org, accessed [date].' dataverse.harvard.edu/dataverse/crowdcountingconsortium returns an AWS WAF bot-challenge (HTTP 202) to a plain GET; the Dataverse REST API is not challenged.

Attribution: *Source: Crowd Counting Consortium, crowdcounting.org*

Cite as: *Crowd Counting Consortium, crowdcounting.org, accessed 2026-12-11.*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.

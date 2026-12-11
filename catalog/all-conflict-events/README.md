# All Conflict Events

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/all-conflict-events/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [Open licences of the four inputs (see this collection's README)](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/all-conflict-events/README.md#licences-of-the-four-inputs).

## What a row is

One conflict, protest or political-violence event, merged from 4
collections this catalog already builds, onto 1 shared schema (AGENTS.md
"The shared event core"). This is this catalog's featured entry point:
the layer that shows a reported event can sit on 1 map next to everything
else this catalog holds, joined by location and date.

**Not included.** AGENTS.md names exactly these 4 inputs for this
collection; widening that set is a maintainer decision, not a builder's.
`conflict-events/ucdp-violent-political-protest` is already open and
built in this catalog and is an obvious future candidate: it shares
UCDP's exact schema and would need only 1 more UNION branch. POLECAT was
considered and dropped (see tools/sources.d/_featured.json
`inputs_note`): its licence record contradicts itself between CC0 and a
research-and-education-only restriction, so this catalog classes it
`noncommercial` until that is resolved.

## Coverage

| Measure | Value |
|---|---|
| Events | 952,348 |
| With a position | 952,348 |
| Countries (`iso3`) | 231 |
| Date range | 1989-01-01 to 2026-12-11 |
| Total fatalities (summed, NULL-safe) | 4,271,316 |

By input collection:

| Input | Rows | With a position |
|---|---|---|
| [`gdelt/gdelt-conflict-events`](../gdelt/gdelt-conflict-events/README.md) | 468,815 | 468,815 |
| [`conflict-events/ucdp-ged`](../conflict-events/ucdp-ged/README.md) | 417,968 | 417,968 |
| [`conflict-events/crowd-counting-consortium`](../conflict-events/crowd-counting-consortium/README.md) | 63,147 | 63,147 |
| [`conflict-events/ucdp-candidate`](../conflict-events/ucdp-candidate/README.md) | 2,418 | 2,418 |

By `geo_precision`:

| geo_precision | Rows |
|---|---|
| `locality` | 466,913 |
| `exact` | 195,837 |
| `adm1` | 115,884 |
| `country` | 94,906 |
| `adm2` | 59,744 |
| `NULL` | 19,064 |

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Licences of the four inputs

Public domain, CC0, CC BY or OGL. GDELT's own terms count as open too. Use it for anything, with attribution where the producer asks for it. AGENTS.md: a derived collection carries the
most restrictive class of its inputs; all 4 inputs below are `open`
(public domain, CC0, CC BY, or GDELT's own terms), so this collection's
own class is `open`, not `share-alike`.

| Input collection | Rows used | Producer | License | Class |
|---|---|---|---|---|
| [`conflict-events/ucdp-ged`](../conflict-events/ucdp-ged/README.md) | 417,968 | Uppsala Conflict Data Program (UCDP), Uppsala University | [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/) | `open` |
| [`conflict-events/ucdp-candidate`](../conflict-events/ucdp-candidate/README.md) | 2,418 | Uppsala Conflict Data Program (UCDP), Uppsala University | [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/) | `open` |
| [`gdelt/gdelt-conflict-events`](../gdelt/gdelt-conflict-events/README.md) | 468,815 | The GDELT Project | [GDELT terms of use](https://www.gdeltproject.org/about.html) | `open` |
| [`conflict-events/crowd-counting-consortium`](../conflict-events/crowd-counting-consortium/README.md) | 63,147 | Crowd Counting Consortium (Harvard Kennedy School / UConn) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | `open` |

## event_class: this catalog's normalized vocabulary

A small vocabulary across all 4 inputs, so a reader can compare them
without learning 3 different coding schemes. Each input's own label
survives verbatim in `event_class_detail`; nothing here replaces it.

| `event_class` | Meaning | Rows | Fatalities (summed) |
|---|---|---|---|
| `armed_conflict` | Organized armed violence between identifiable forces (a state's armed forces, a rebel group, another organized non-state armed group). | 564,954 | 2,997,085 |
| `coercion_repression` | Coercion short of the violence above: blockade, property seizure or destruction, arrest or detention, expulsion, or another restriction one side imposes on another. | 178,226 | n/a (no input in this class reports fatalities) |
| `one_sided_violence` | Violence by an organized actor against people who are not fighting back with organized force of their own. | 118,366 | 1,274,226 |
| `protest_demonstration` | Collective public demonstration, protest, rally, march or civil disobedience. | 90,802 | 5 |

The mapping, by input:

- **UCDP** (`ucdp-ged`, `ucdp-candidate`): from UCDP's own `type_of_violence`
  ([GED Codebook v26.1](https://ucdp.uu.se/downloads/ged/ged261.pdf)).
  Code 1 (state-based conflict) and code 2 (non-state conflict) both map to
  `armed_conflict` (both sides use organized armed force); code 3
  (one-sided violence) maps to `one_sided_violence`.
- **GDELT** (`gdelt/gdelt-conflict-events`): from GDELT's own CAMEO
  `event_root_code`
  ([GDELT Event Codebook V2.0](https://data.gdeltproject.org/documentation/GDELT-Event_Codebook-V2.0.pdf),
  [CAMEO event code lookup](https://www.gdeltproject.org/data/lookups/CAMEO.eventcodes.txt)).
  14 PROTEST maps to `protest_demonstration`; 17 COERCE maps to
  `coercion_repression`; 18 ASSAULT and 20 USE UNCONVENTIONAL MASS VIOLENCE
  both map to `one_sided_violence`; 19 FIGHT maps to `armed_conflict`.
- **Crowd Counting Consortium** (`conflict-events/crowd-counting-consortium`):
  every row maps to `protest_demonstration`. CCC's own `event_type` free
  text (Phase 3 coding guidelines, same Harvard Dataverse record as the
  CSV) names only demonstrations, protests, rallies, marches, civil
  disobedience and counter-protests in this release; none describes
  organized armed violence.

## Quirks

- **`event_id` is re-namespaced for 1 input only.** ucdp-ged, ucdp-candidate
  and crowd-counting-consortium already carry a globally-stable, namespaced
  `event_id`; this collection prepends `'gdelt-conflict-events-'` to
  gdelt-conflict-events's own bare `GlobalEventID` for the same reason.
  Verified unique across all 952,348 rows at build time.
- **`fatalities` is NULL for every GDELT row.** GDELT carries no casualty
  count; do not read a NULL here as 0.
- **`source_url` is NULL for every UCDP row.** UCDP cites a source by name
  and date, not a URL (see ucdp-ged's own AGENTS.md).
- **No NULL geometry in this release.** All 4 inputs already carry a
  position for every row they publish; a future rebuild could still carry
  an unlocated row from an input, and this collection would keep it with a
  NULL geometry rather than drop it, per AGENTS.md.
- **This collection's own `gpio check all`:** Spatial Order Analysis: | ✓ Data appears to be spatially ordered (a typical query reads 4% of the bytes, efficiency 0.98) | Spec Validation: | ✓ 40 checks passed

## What this must not be used for

Do not use this collection to target anything or anyone. Positions are as
each producer reported them (UCDP, GDELT or CCC); this catalog has not
verified any position, death count or attribution, and has not re-checked
any producer's own coding. `geo_precision` varies by source: a `country`
or `adm1` row is a centroid, not a located incident, and GDELT alone puts
roughly a third of its rows on such a centroid (see
`gdelt/gdelt-conflict-events`'s own README).

## Licence

License: [Open licences of the four inputs (see this collection's README)](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/all-conflict-events/README.md#licences-of-the-four-inputs).

See the root README's Licenses section for what each class means.

## Where to fix the data

An error in a producer's own coding or coordinates belongs with that
producer (see each input collection's own README). A merge or mapping
error belongs in [an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this repository.

## Further reading

- [Licences of the four inputs](#licences-of-the-four-inputs), above, for each producer's own terms
- [UCDP GED Codebook, Version 26.1](https://ucdp.uu.se/downloads/ged/ged261.pdf)
- [GDELT Event Codebook V2.0](https://data.gdeltproject.org/documentation/GDELT-Event_Codebook-V2.0.pdf)
- Cite the input collection a row's `source` column names, not this collection: UCDP GED/Candidate (conflict-events/ucdp-ged, conflict-events/ucdp-candidate in this catalog; Shawn Davies, Thérése Pettersson, Magnus Öberg, Organized violence 1989–2025, Journal of Peace Research, 2026, and Sundberg & Melander 2013), GDELT (gdelt/gdelt-conflict-events; The GDELT Project, gdeltproject.org), Crowd Counting Consortium (conflict-events/crowd-counting-consortium; Crowd Counting Consortium, crowdcounting.org).

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`all-conflict-events.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/all-conflict-events/all-conflict-events.parquet) | 18.7 MB |
| PMTiles | [`all-conflict-events.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/all-conflict-events/all-conflict-events.pmtiles) | 31.5 MB |

Row count: 952,348 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Source collection (default) | Colour by `source`: which of the 4 input collections reported the event. The default, because this collection exists to show that these 4 producers can sit on 1 map. |
| Event class | Colour by `event_class`, this catalog's normalized vocabulary across all 4 inputs. See the README for the mapping from each input's own coding. |
| Fatalities | Colour and radius by `fatalities`, square-root scaled. Always NULL (fallback colour, no radius scaling beyond the minimum) for `gdelt/gdelt-conflict-events` rows, which carry no casualty count. |
| Location precision | Colour by `geo_precision`. Gray marks `country` (a producer's own country centroid) and also a NULL row: neither is a located point. |
| Year | Colour by `year`, in decade-scale bands. |
| Curated vs machine-coded | Colour by `source`, grouped to 2 classes: UCDP GED/Candidate and Crowd Counting Consortium are each coded by a research team against a documented protocol; GDELT is coded automatically by its own NLP pipeline. |

## Source and license

Producer: [Uppsala Conflict Data Program (UCDP), Uppsala University](https://ucdp.uu.se/), [The GDELT Project](https://www.gdeltproject.org/), [Crowd Counting Consortium (Harvard Kennedy School / UConn)](https://ash.harvard.edu/programs/crowd-counting-consortium/).
Original source: [All conflict events: UCDP GED & Candidate, GDELT conflict events, Crowd Counting Consortium, merged](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/collections/build_all-conflict-events.py).

Mirrored release: **Merged at build time from each input's current release; see collection.json `input_versions` and `derived_at` for exactly which release of each**.

License: [Open licences of the four inputs (see this collection's README)](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/all-conflict-events/README.md#licences-of-the-four-inputs). CORRECTED 2026-12-11 (this build pass). This entry read license_class share-alike, which is wrong: AGENTS.md 'Licenses: prominent, not structural' makes a derived collection carry the most restrictive class of its inputs, and defines open as 'public domain, CC0, CC BY, OGL, GDELT's own terms' and share-alike as 'ODbL or CC BY-SA'. The 4 inputs are CC BY 4.0 (ucdp-ged, ucdp-candidate), GDELT's own terms (gdelt-conflict-events) and CC0 1.0 (crowd-counting-consortium); none is ODbL or CC BY-SA, so none is share-alike and the correct class is open. tools/derived_common.py derived_license_class(), called from the builder, computes this from the registry and would raise if a future input widened it past open. The STAC `license` field itself is 'other' because no single SPDX id covers a CC-BY-plus-CC0-plus-GDELT-terms mix; `license_class` (not `license`) is what AGENTS.md's Licenses section and the license:<class> keyword read.

Attribution: *Source: Uppsala Conflict Data Program (UCDP), Department of Peace and Conflict Research, Uppsala University, ucdp.uu.se; The GDELT Project, gdeltproject.org; Crowd Counting Consortium, crowdcounting.org. This catalog merged the four; it did not produce the underlying data.*

Cite as: *Cite the input collection a row's `source` column names, not this collection: UCDP GED/Candidate (conflict-events/ucdp-ged, conflict-events/ucdp-candidate in this catalog; Shawn Davies, Thérése Pettersson, Magnus Öberg, Organized violence 1989–2025, Journal of Peace Research, 2026, and Sundberg & Melander 2013), GDELT (gdelt/gdelt-conflict-events; The GDELT Project, gdeltproject.org), Crowd Counting Consortium (conflict-events/crowd-counting-consortium; Crowd Counting Consortium, crowdcounting.org).*

This collection is not a format conversion of one producer's file. It is this catalog's own merge of 4 already-built collections onto one shared schema (AGENTS.md 'The shared event core'): event_id (re-namespaced per source so it is unique across the merge), event_date, iso3, geo_precision, fatalities, source_url, geometry, plus `source` (which input the row came from) and `event_class`/`event_class_detail` (this catalog's normalized vocabulary, mapped from each input's own coding; see the README). No row's own fields are reinterpreted beyond that mapping.
The producer does not endorse this mirror.

# Handoff

## Status (2026-12-11)

Published. The catalog is live at
<https://source.coop/portolan-mirrors/osint-catalog>, and the bytes are at
<https://data.source.coop/portolan-mirrors/osint-catalog/catalog.json>.

The first publish carried 22 of the 45 planned collections, 1,857,604
rows, 24 data files and 191 metadata files. rashid 0.4.0 reports 0 errors
on the local tree, and `tests/run_all.py` passes every gate. The host
honours range requests and sends permissive CORS headers.

18 collections carry a geometry and a thumbnail. chiitiler draws each one
from the collection's own MapLibre style over the Protomaps basemap that
tiles.portolan-sdi.org serves. See `docs/thumbnail-framing.tsv` for the
framing of each, and for the 2 weak results.

The research was done by web agents on 2026-12-11 and is uneven. Check
every claim marked **UNVERIFIED** in `docs/research/` on the source page
before a builder relies on it.

## Purpose, in one query

```sql
-- What happened near this port, and which sanctioned ships called there?
SELECT e.source, e.event_date, e.event_class, e.fatalities,
       v.vessel_name, v.imo, v.port_name
FROM 'all-conflict-events.parquet' e
JOIN 'gur-port-visits.parquet' v
  ON ST_DWithin(e.geometry, v.geometry, 0.1)
WHERE e.event_date >= DATE '2025-01-01';
```

Every collection should make a join like this possible and cheap. That
means stable keys, valid CRS84 geometry, a common `event_date`, an
`iso3` column, and a recipe in its AGENTS.md that runs.

## Decisions already made (maintainer, 2026-12-11)

1. **ACLED is out.** Its EULA (https://acleddata.com/eula §3.1) allows
   only transformative non-commercial outputs that cannot be
   reverse-engineered, and forbids a "functional substitute". UCDP GED
   (CC BY 4.0) is the curated event anchor instead.
2. **GUR shadow fleet: publish with a rights-reserved notice.** GUR grants
   no license. The catalog hosts the data with a bold notice: no open
   license, all rights GUR, published for research and sanctions-compliance
   use, takedown on request. `gur-masters` drops `dob` and `tin`.
   License class `rights-reserved`.
3. **No-license OSINT exports: mirror with attribution and a takedown
   notice.** This covers Bellingcat's TimeMap `api.json`, CIR Sudan
   Witness, and the GeoConfirmed KML. These producers publish official
   download endpoints but state no license. License class `rights-reserved`.
4. **DeepStateMap and ISW: link-only.** Their terms expressly forbid
   redistribution and proxying (DeepState) or any use without written
   consent (ISW). Draft permission requests are in
   [outreach.md](outreach.md).
5. **GDELT: the full Events 2.0 archive** (2015 to now), plus a conflict
   slice, an H3 grid, Mentions for conflict events, and a slim GKG for
   conflict-event articles. Full GKG is link-only. The measurements are in
   [research/gdelt.md](research/gdelt.md). The GKG size must be
   checkpointed with the maintainer after a one-day measurement.
6. **Reuse the Portolan registry.** UNOSAT and FIRMS already exist as
   Portolan catalogs. This catalog builds OSINT slices of them and does
   not re-mirror them. See [registry-reuse.md](registry-reuse.md).
7. **Tiles with tylertoo.** Point layers keep as many points as fit in a
   500 KB compressed tile. See the brief.
8. **Destination:** `s3://portolan-mirrors/osint-catalog`, GitHub
   `portolan-mirrors/osint-catalog`.

## Build order

The full per-collection list is in `tools/sources.d/*.json`, with tier,
mode and license class.

**Phase 0: tooling.** Step 0 of [BUILDER_BRIEF.md](BUILDER_BRIEF.md).

**Phase 1: tier 1.**

- `shadow-fleet-sanctions`: port the GUR build first. It has the most
  work done (code, tests and v0.1 data in `staging/gur-v0.1/`). Rename
  the collections to `gur-*` and rebuild them with sibling tooling.
- `conflict-events`: `ucdp-ged`, `ucdp-candidate`.
- `gdelt`: `gdelt-events`, `gdelt-conflict-events`, `gdelt-event-grid`.
  These need the cloud workspace.
- `damage-assessments`: the UNOSAT slices for Gaza and Ukraine.
- `signals`: the FIRMS conflict-zone slice.
- `shadow-fleet-sanctions`: `ofac-sdn-vessels-aircraft`,
  `uk-sanctions-list`.
- `investigations`: `bellingcat-ukraine-civilian-harm`.
- `reference`: every reference entry. These are cheap: metadata plus a
  join recipe.

**Phase 2: tier 2.** POLECAT, CCC, UCDP VPP, VIEWS plus PRIO-GRID,
Sudan Witness, GeoConfirmed, the UNOSAT Sudan and Syria slices, Ukraine
air-raid alerts, and the GDELT Mentions and slim GKG.

**Phase 3: tier 3 and derived.** `sanctioned-vessels` crosswalk, ICIJ
Offshore Leaks (the geocoding approach needs a maintainer decision), and
last, `all-conflict-events`, the featured entry point.

## Reversed decisions

- **Decisions 3 and 4 on frontlines are reversed (maintainer, 2026-12-11).**
  The catalog held `deepstatemap` and `isw-control-of-terrain` as
  `link-only` collections. Both are now removed, and the `frontlines`
  group is removed with them, because it held nothing else. The
  maintainer's reason: a Portolan collection that gives a reader no way
  to get the data is not worth publishing. Both producers forbid
  redistribution, so neither could ever hold data here. The research is
  not lost. Each one has a GitHub issue that records the producer's exact
  terms, so a later change in those terms can revive the collection.
  `link-only` stays a valid mode. `gdelt-gkg` still uses it, for a
  different reason, which the note below covers.
- **`gdelt-gkg` uses `link-only` for the wrong reason.** AGENTS.md
  defines `link-only` as "the producer's terms forbid mirroring". GDELT's
  terms are open and allow mirroring. `gdelt-gkg` is link-only because it
  measures 2.90 TB zipped, not because of its terms. The mode label and
  the reason do not match. Decide whether to add a mode for "too large to
  mirror here" or to widen what `link-only` means. It is tier 2 and
  unbuilt, so nothing is blocked.

## Open decisions (maintainer)

1. **ICIJ geocoding.** Offshore Leaks addresses are free text. The options
   are to geocode with an open geocoder (Pelias or Nominatim on
   Overture/OSM data, ODbL), to match only the country, or to skip
   geometry. The share-alike terms (ODbL, CC BY-SA) carry through to any
   derivative.
2. **POLECAT license and size. This decision now blocks the build.** A
   live check on 2026-12-11 found that the Harvard Dataverse record
   contradicts itself. The `license` field says CC0 1.0. The record's own
   `notesText` field says, verbatim: "THESE MATERIALS ARE SUBJECT TO
   COPYRIGHT PROTECTION AND MAY ONLY BE USED AND COPIED FOR RESEARCH AND
   EDUCATIONAL PURPOSES", with "Copyright (c) 2023 Leidos". The registry
   now carries `license_class: noncommercial`, which is the cautious
   reading, pending your call. Three more facts for that call:
   - The record is stale. Its last update was 2024-08-16, version 62,
     with 7 annual files for 2018 to 2024. It holds no 2025 or 2026 data,
     although it is described as weekly.
   - It is CIA-funded, per its own metadata.
   - The duplication rate is still unmeasured. A formal check needs a
     bulk download.
   POLECAT is tier 2, so it does not block the first publish. If the
   class stays `noncommercial`, POLECAT can never feed
   `all-conflict-events`, which takes open and share-alike inputs only.
3. **VIEWS share-alike.** VIEWS is CC BY-SA 4.0, which makes any
   collection derived from it share-alike. Keep it out of
   `all-conflict-events`, which takes no forecasts anyway.
4. **Outreach.** Send the drafts in [outreach.md](outreach.md). A reply
   can move a collection from link-only to mirror, or from rights-reserved
   to a named license.
5. **Ops sync.** Add this repository to `sync/manifest.yml` in portolan-ops
   so the ops-sync blocks stay current. The siblings' `.claude/hooks/`
   writing checker was not copied at scaffold time. Bring it in through
   ops sync, or copy it by hand from maritime-data-catalog.
6. **GKG size. The measured number is about twice the dossier's guess.**
   A count over `masterfilelist.txt` on 2026-12-11 found 406,825 GKG
   files, 2.90 TB zipped. The dossier estimated about 1.5 TB. The
   `gdelt-gkg` link-only entry now records 2.9 TB. The CSV-to-Parquet
   compression ratio is still unmeasured, because the GKG zips return
   0-byte responses from the maintainer's network. This number is
   stronger than the one-day sample that decision 5 asked for, so treat
   the one-day measurement as done.
7. **Refresh cadence.** UCDP Candidate is monthly, GDELT every 15 minutes,
   and GUR is irregular. Use the `automated-catalog-updates` skill after
   the first publish, and pick a cadence per collection.

## First-build checklist

1. Step 0 of [BUILDER_BRIEF.md](BUILDER_BRIEF.md): copy and rename the
   siblings' tooling and tests.
2. Merge `tools/sources.d/*.json` into `tools/sources.json` with the
   group list and the `featured` entry.
3. One builder per Tier 1 collection, in the order above. Re-verify each
   source as you go, and fix the dossier and the registry.
4. A style-plan checkpoint with the maintainer before tiling. Profile each
   collection with DuckDB first.
5. `tools/make_catalog.py`, `tools/icons.py`, `tests/run_all.py`.
6. `tools/upload_data.py --confirm`, then merge so CI publishes the
   metadata.
7. Run the `portolan:catalog-grader` skill and fix what it reports.
8. Register with the `portolan:register-catalog` skill.

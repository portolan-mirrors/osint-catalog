# Handoff

## Status (2026-12-11)

Scaffold only. The repository holds the agent instructions, a build brief,
cited research dossiers, a draft registry, and the code, tests and v0.1
data of the unpublished `gur-shadow-fleet` build. There are no builders,
no `catalog/`, and nothing is published.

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
- `frontlines`: `deepstatemap`, `isw-control-of-terrain` (link-only).
- `reference`: every reference entry. These are cheap: metadata plus a
  join recipe.

**Phase 2: tier 2.** POLECAT, CCC, UCDP VPP, VIEWS plus PRIO-GRID,
Sudan Witness, GeoConfirmed, the UNOSAT Sudan and Syria slices, Ukraine
air-raid alerts, and the GDELT Mentions and slim GKG.

**Phase 3: tier 3 and derived.** `sanctioned-vessels` crosswalk, ICIJ
Offshore Leaks (the geocoding approach needs a maintainer decision), and
last, `all-conflict-events`, the featured entry point.

## Open decisions (maintainer)

1. **ICIJ geocoding.** Offshore Leaks addresses are free text. The options
   are to geocode with an open geocoder (Pelias or Nominatim on
   Overture/OSM data, ODbL), to match only the country, or to skip
   geometry. The share-alike terms (ODbL, CC BY-SA) carry through to any
   derivative.
2. **POLECAT size and noise.** It is machine-coded like GDELT. Check the
   size and the duplication rate before mirroring.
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
6. **Refresh cadence.** UCDP Candidate is monthly, GDELT every 15 minutes,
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

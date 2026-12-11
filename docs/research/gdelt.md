# Research: GDELT 2.0

Research date: 2026-12-11. Tags: **[A]** attested on the producer's page,
**[M]** measured by this project, **[R]** researched elsewhere,
**UNVERIFIED**.

Verification pass, 2026-12-11: every URL in `tools/sources.d/gdelt.json`
was checked live. No download URL 404s. Findings are marked **[V]**
(verified this pass). One finding corrects a size estimate the maintainer
should see: the GKG archive is about 2.9 TB zipped, not about 1.5 TB.

## License

**[V]** Re-read in full on https://www.gdeltproject.org/about.html,
2026-12-11. Exact text: "You may redistribute, rehost, republish, and
mirror any of the GDELT datasets in any form." ... "any use or
redistribution of the data must include a citation to the GDELT Project
and a link to this website (https://www.gdeltproject.org/)." The page
also states: "all datasets released by the GDELT Project are available
for unlimited and unrestricted use for any academic, commercial, or
governmental use of any kind without fee." License class `open` is
confirmed: the only requirements found are attribution and a link back,
and the page explicitly allows commercial use. The registry's
`license_note` for every `gdelt.json` entry now carries this full quote.

## Streams

| Stream | Unit | Files | Notes |
|---|---|---|---|
| Events 2.0 | one coded event (actor 1, action, actor 2) | `YYYYMMDDHHMMSS.export.CSV.zip` every 15 min, from 2015-02-18 | **[V]** 61 tab-separated columns, no header, confirmed by counting every field in the Event Codebook V2.0 PDF. CAMEO event codes, Goldstein scale, tone, actor and action geography |
| Mentions | one article mentioning an event | `.mentions.CSV.zip` | **[V]** 16 tab-separated columns, confirmed from the same codebook's Mentions Table section. Links `GlobalEventID` to `MentionIdentifier` (the article URL), with confidence and character offsets |
| GKG 2.1 | one article | `.gkg.csv.zip` | **[V]** 27 tab-separated columns, confirmed by reading the GKG codebook's Extracted Fields section in order. Themes, persons, organizations, locations, tone, GCAM, images. The multi-TB part |
| Events 1.0 | daily files 1979 to 2015-02 | `http://data.gdeltproject.org/events/` | Not planned now |

Manifests: `http://data.gdeltproject.org/gdeltv2/lastupdate.txt` (latest
three files, with size and MD5) and `.../masterfilelist.txt` (every file
since 2015) **[M]**, both re-verified 2026-12-11: `lastupdate.txt`
resolves (200, 3 lines, one row per stream for the most recent 15-minute
batch); `masterfilelist.txt` resolves (200, 1,220,526 lines,
130,318,932 bytes, first line `20150218230000`, last line
`20261211143000` matching the current `lastupdate.txt` batch).
`http://` redirects (301) to `https://`, confirmed on both files and on
the documentation PDFs, so use `curl -L`.

Codebooks (link these from `table:columns`), all re-verified 2026-12-11,
all resolve 200 on GDELT's own domain:
- Event codebook V2.0: http://data.gdeltproject.org/documentation/GDELT-Event_Codebook-V2.0.pdf (381,630 bytes)
- GKG codebook V2.1: http://data.gdeltproject.org/documentation/GDELT-Global_Knowledge_Graph_Codebook-V2.1.pdf (434,652 bytes)
- CAMEO manual: http://data.gdeltproject.org/documentation/CAMEO.Manual.1.1b3.pdf (791,237 bytes)
- CAMEO event code list, attested on GDELT's own domain (no longer third
  party): https://www.gdeltproject.org/data/lookups/CAMEO.eventcodes.txt
  (200, 311 lines: a header plus 310 codes)
- Goldstein scale lookup, same domain: https://www.gdeltproject.org/data/lookups/CAMEO.goldsteinscale.txt (200, 3,165 bytes)
- Column headers: https://github.com/linwoodc3/gdelt2HeaderRows (third party, **[R]**, not re-checked this pass; prefer the attested lookups above)

## FIPS 10-4 vs ISO 3166

**[V]** Confirmed on GDELT's own codebooks, read 2026-12-11. The Event
Codebook V2.0 states: "Actor country codes are recorded in the FIPS 10-4
country code standard rather than the ISO 3166 standard used in GKG."
The GKG Codebook V2.1 adds: "GDELT continues to use the FIPS10-4 codes
under USG guidance while GNS continues its formal transition to the
successor Geopolitical Entities, Names, and Codes (GENC) Standard (the
US Government profile of ISO 3166)." So country codes differ by table
and are mid-transition even within GDELT's own description.

For a citable public FIPS-to-ISO crosswalk a builder can use: the DataHub
"Comprehensive country codes" table,
https://datahub.io/core/country-codes/_r/-/data/country-codes.csv
(third party, **[R]**, confirmed resolves and parses 2026-12-11; its
header row includes both `FIPS` and `ISO3166-1-Alpha-2`/`ISO3166-1-Alpha-3`
columns). FIPS 10-4 itself was withdrawn as a US federal standard in
2008, so no current government-hosted CSV crosswalk was found; this is
the best public substitute identified this pass.

## Measurements (2026-12-11) [M]

These come from the 44 Events files from 00:00 to 10:45 UTC on
2026-12-11, read with DuckDB. The files have no header, so DuckDB names the columns
`column00` to `column60`: `column51` is `ActionGeo_Type`, `column56` and
`column57` are lat and long, and `column28` is `EventRootCode`. In the
codebook, ActionGeo_Type 1 is a country, 2 a US state, 3 a US city, 4 a
world city and 5 a world state.

| Measure | Value |
|---|---|
| Events | 46,470 (about 100k a day) |
| With ActionGeo coordinates | 44,778 (96%) |
| ActionGeo_Type 1 (country centroid) | 9,978 (21%) |
| ActionGeo_Type 2 or 5 (ADM1 centroid) | 7,768 (17%) |
| ActionGeo_Type 3 or 4 (city or landmark) | 27,032 (58%) |
| CAMEO root codes 14, 17, 18, 19, 20 (protest, coerce, assault, fight, mass violence) | 5,286 (11%) |
| Distinct source URLs | 8,932 |
| Zipped size (GDELT's own) | 2.8 MB |
| CSV size | 18 MB |
| Parquet, zstd level 9, sorted by lon/lat | 1.9 MB |

Extrapolated to 2015 to the end of 2026, at higher volumes in 2015 to
2019:

| Stream | CSV | GDELT zips | Parquet (zstd) |
|---|---|---|---|
| Events | 200 to 300 GB **UNVERIFIED** (extrapolated, not measured) | 40.4 GB **[V]**, measured in full from masterfilelist.txt 2026-12-11 (406,820 files, 40,411,480,873 bytes, 2015-02-18 to present) | 20 to 30 GB **UNVERIFIED** |
| GKG | over 10 TB **UNVERIFIED** | 2.9 TB **[V]**, measured in full from masterfilelist.txt 2026-12-11 (406,825 files, 2,902,316,475,041 bytes, average 7,134,070 bytes/file) — CORRECTS the earlier guess of about 1.5 TB, which was roughly half the real total | about 1 TB **UNVERIFIED** |

The GKG zip downloads still returned 0 bytes from the maintainer's
network on 2026-12-11 (Events and the manifests worked), so the GKG
column profile and compression ratio (CSV and Parquet sizes) remain
unmeasured. The zipped total above is now measured directly from the
manifest, which lists the real size of every GKG file ever published,
so it is a hard number, not an extrapolation; only the CSV and Parquet
conversions still need the cloud workspace to measure.

## Build design

- `gdelt-events`: every Events row. Partitioned `year=/month=` by
  `DATEADDED`. Add:
  - geometry from ActionGeo lat/long, NULL when missing;
  - `geo_precision` from `ActionGeo_Type`;
  - `event_root_desc`, `event_code_desc` and `quad_class_desc` from CAMEO;
  - `iso3` from the FIPS country code. GDELT uses FIPS 10-4, not ISO, so
    cite the crosswalk.

  Deduplicate on `GlobalEventID`.
- `gdelt-conflict-events`: root codes 14 and 17 to 20, geolocated only.
  Same schema. Tiled for all years.
- `gdelt-event-grid`: H3 r4 and r6 per month. Columns:
  - event count;
  - conflict count;
  - mean Goldstein;
  - mean tone;
  - `NumArticles` sum;
  - the precise-only count, which excludes country and ADM1 centroids so
    they do not create fake hotspots.

  It joins to `worldpop-h3` on the cell.
- `gdelt-mentions`: Mentions rows for conflict events only. Partitioned
  by month.
- `gdelt-gkg-conflict`: GKG rows whose `DocumentIdentifier` appears in
  `gdelt-mentions`. Drop GCAM, the bulk of the bytes. Sort by
  `DocumentIdentifier` so one URL lookup is a single range read.
  Measure one day first, and checkpoint the projected total with the
  maintainer.
- `gdelt-gkg-locations`: explode `V2Locations` (`type#name#country#adm1#
  adm2#lat#lon#featureID#offset;...`) into one point per place mention
  in those articles.
- `gdelt-gkg` (link-only, full): `masterfilelist.txt`, the URL pattern,
  and the public BigQuery table `gdelt-bq.gdeltv2.gkg_partitioned`.

Join chain, which goes in AGENTS.md as a recipe that has been run:
`GlobalEventID` → `gdelt-mentions.MentionIdentifier` →
`gdelt-gkg-conflict.DocumentIdentifier`.

## Caveats for the README

- GDELT is machine-coded from news. One real event can produce many
  rows, and coding errors are common. Treat counts as media attention,
  not ground truth. Point to `ucdp-ged` for curated events.
- Centroid stacking: 38% of geolocated events sit on a country or ADM1
  centroid. A map of raw points shows false hotspots at capitals and
  centroids. The default style dims centroid points.
- Volume changed over time with GDELT's source list. Never compare raw
  counts across years without normalizing by the total event count for
  that period.
